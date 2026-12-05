"""Crop the MEL 2020 LiDAR tile around the Lille belfry and derive height + section profiles.
Usage: python -I lidar_crop_profile.py <tile.laz> <out_dir>
Outputs in out_dir: beffroi_crop.laz, beffroi_crop.ply, profile.csv, lidar_summary.json
"""
import sys, json, csv
from pathlib import Path
import numpy as np
import laspy
from scipy.spatial import ConvexHull

src, out = Path(sys.argv[1]), Path(sys.argv[2])
# Tower axis: IGN survey point 5935002 (paratonnerre, axe et base), from OSM node 670183721
AX, AY = 704944.36, 7059295.28
R_CROP = 40.0
R_TOWER = 9.0  # radius (m) around axis used to isolate the tower shaft (shaft ~10-11 m square)

pts = []
with laspy.open(src) as f:
    hdr = f.header
    for ch in f.chunk_iterator(2_000_000):
        x, y = np.asarray(ch.x), np.asarray(ch.y)
        m = (x - AX) ** 2 + (y - AY) ** 2 <= R_CROP ** 2
        if m.any():
            pts.append(ch[m])
crop = laspy.ScaleAwarePointRecord.empty(hdr.point_format) if not pts else None
new = laspy.LasData(laspy.LasHeader(point_format=hdr.point_format, version=hdr.version))
new.header.scales, new.header.offsets = hdr.scales, hdr.offsets
for v in hdr.vlrs:
    if v.user_id in ("LASF_Projection", "liblas"):
        new.header.vlrs.append(v)
new.points = laspy.ScaleAwarePointRecord(np.concatenate([p.array for p in pts]), hdr.point_format, hdr.scales, hdr.offsets)
new.write(out / "beffroi_crop.laz")

x, y, z = np.asarray(new.x), np.asarray(new.y), np.asarray(new.z)
cls = np.asarray(new.classification)
n = len(x)
print("cropped points:", n)
cls_counts = {int(c): int((cls == c).sum()) for c in np.unique(cls)}
print("classes:", cls_counts)

# --- PLY (binary little endian), local coords relative to axis to keep float32 precision
has_rgb = "red" in new.point_format.dimension_names
dt = [("x", "<f4"), ("y", "<f4"), ("z", "<f4"), ("intensity", "<u2"), ("classification", "u1")]
if has_rgb:
    dt += [("red", "u1"), ("green", "u1"), ("blue", "u1")]
arr = np.empty(n, dtype=dt)
arr["x"], arr["y"], arr["z"] = x - AX, y - AY, z
arr["intensity"] = np.asarray(new.intensity); arr["classification"] = cls
if has_rgb:
    for c in ("red", "green", "blue"):
        v = np.asarray(new[c]).astype(np.uint32)
        arr[c] = (v >> 8) if v.max() > 255 else v
with open(out / "beffroi_crop.ply", "wb") as fh:
    props = "".join(f"property {'float' if t[1]=='<f4' else ('ushort' if t[1]=='<u2' else 'uchar')} {t[0]}\n" for t in dt)
    fh.write((f"ply\nformat binary_little_endian 1.0\ncomment EPSG:2154 local origin X={AX} Y={AY}; Z = altitude IGN69 (m)\n"
              f"element vertex {n}\n{props}end_header\n").encode())
    fh.write(arr.tobytes())

# --- ground: class 2 points 12-40 m from axis
r = np.hypot(x - AX, y - AY)
noise = np.isin(cls, [7, 18])
g = (cls == 2) & (r > 12)
ground_z = float(np.median(z[g])) if g.any() else float(np.percentile(z[~noise], 1))
ground_ring = {f"{a}-{b}m": float(np.median(z[g & (r >= a) & (r < b)])) for a, b in [(12, 20), (20, 30), (30, 40)] if (g & (r >= a) & (r < b)).any()}

# --- top of spire: highest non-noise points near axis
near = (r <= R_TOWER) & ~noise
order = np.argsort(z[near])[::-1][:10]
top = [{"z": round(float(z[near][i]), 2), "dx": round(float(x[near][i] - AX), 2), "dy": round(float(y[near][i] - AY), 2),
        "class": int(cls[near][i])} for i in order]
zmax = float(z[near].max())
noise_top = sorted(z[noise & (r <= R_TOWER)].tolist())[-5:]

# NOTE: below ~28 m above ground, slices also contain Hotel de Ville roofs/courtyard; widths there are not the tower.
# --- orientation from upper shaft points (40-60 m above ground, within R_TOWER)
hag = z - ground_z
shaft = near & (hag > 40) & (hag < 62)
P = np.column_stack([x[shaft] - AX, y[shaft] - AY])


def min_area_rect(P):
    hull = P[ConvexHull(P).vertices]
    best = None
    for i in range(len(hull)):
        e = hull[(i + 1) % len(hull)] - hull[i]
        th = np.arctan2(e[1], e[0])
        c, s = np.cos(-th), np.sin(-th)
        Q = hull @ np.array([[c, -s], [s, c]]).T
        w, h = np.ptp(Q[:, 0]), np.ptp(Q[:, 1])
        if best is None or w * h < best[0]:
            best = (w * h, th, w, h)
    return best


area, th, w, h = min_area_rect(P)
cov = np.cov(P.T); ev, evec = np.linalg.eigh(cov)
pca_angle = np.degrees(np.arctan2(evec[1, -1], evec[0, -1]))
# bearing (from north, clockwise) of the two rectangle axes
brg_a = (90 - np.degrees(th)) % 180
brg_b = (brg_a + 90) % 180
ua = np.array([np.cos(th), np.sin(th)]); ub = np.array([-np.sin(th), np.cos(th)])


def widths(mask, pct=(1, 99)):
    Q = np.column_stack([x[mask] - AX, y[mask] - AY])
    a, b = Q @ ua, Q @ ub
    if len(Q) < 5:
        return np.nan, np.nan, np.nan, np.nan
    wa = np.percentile(a, pct[1]) - np.percentile(a, pct[0])
    wb = np.percentile(b, pct[1]) - np.percentile(b, pct[0])
    return wa, wb, float((a.min() + a.max()) / 2), float((b.min() + b.max()) / 2)  # midrange centre


rows = []
for z0 in np.arange(np.floor(ground_z), np.ceil(zmax) + 2, 2.0):
    m = near & (z >= z0) & (z < z0 + 2)
    cnt = int(m.sum())
    wa, wb, ca, cb = widths(m) if cnt else (np.nan,) * 4
    full_a = float(np.ptp((np.column_stack([x[m] - AX, y[m] - AY]) @ ua))) if cnt else np.nan
    full_b = float(np.ptp((np.column_stack([x[m] - AX, y[m] - AY]) @ ub))) if cnt else np.nan
    rows.append({"z": round(float(z0), 1), "z_above_ground": round(float(z0 - ground_z), 1),
                 "width_a": round(wa, 2) if cnt else "", "width_b": round(wb, 2) if cnt else "",
                 "width_a_full": round(full_a, 2) if cnt else "", "width_b_full": round(full_b, 2) if cnt else "",
                 "center_a_midrange": round(ca, 2) if cnt else "", "center_b_midrange": round(cb, 2) if cnt else "", "n_points": cnt})
with open(out / "profile.csv", "w", newline="") as fh:
    wr = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); wr.writeheader(); wr.writerows(rows)

# density: tower points above 25 m HAG within R_TOWER; roof-like (top-down) density ~ points / footprint area
tower = near & (hag > 25)
dens = {
    "tower_points_above_25m_hag": int(tower.sum()),
    "points_per_m2_projected_on_shaft_footprint(~10.2x10.2)": round(tower.sum() / (10.2 * 10.2), 1),
    "ground_density_pts_per_m2_ring_20_40m": round(int(((cls == 2) & (r > 20) & (r <= 40)).sum()) / (np.pi * (40 ** 2 - 20 ** 2)), 1),
    "all_points_density_pts_per_m2_crop": round(n / (np.pi * R_CROP ** 2), 1),
}
summary = {
    "source": str(src.name), "crs": "EPSG:2154 + IGN69 heights (per MEL metadata)", "axis_l93": [AX, AY],
    "crop_radius_m": R_CROP, "n_points_crop": n, "classes": cls_counts,
    "ground_z_median_class2_12_40m": round(ground_z, 2), "ground_rings": ground_ring,
    "top_points": top, "max_z_non_noise": round(zmax, 2), "noise_points_near_axis_top_z": noise_top,
    "total_height_m": round(zmax - ground_z, 2),
    "shaft_orientation": {"n_points_used": int(shaft.sum()), "hag_range": [40, 62],
                          "mrr_width_axis_a_m": round(w, 2), "mrr_width_axis_b_m": round(h, 2),
                          "axis_a_bearing_deg": round(brg_a, 1), "axis_b_bearing_deg": round(brg_b, 1),
                          "pca_major_axis_angle_from_east_deg": round(float(pca_angle), 1)},
    "density": dens,
}
json.dump(summary, open(out / "lidar_summary.json", "w"), indent=1)
print(json.dumps(summary, indent=1))
