import sys, numpy as np, trimesh
from trimesh.intersections import mesh_plane
mesh = trimesh.load(sys.argv[1], force="mesh"); mod = trimesh.load(sys.argv[2], force="mesh")
def hw(m, z):
    s = mesh_plane(m, [0,0,1], [0,0,z*1000])
    if len(s) == 0: return np.nan
    p = s.reshape(-1,3)[:,:2]/1000
    p = p[(np.abs(p[:,0])<8)&(np.abs(p[:,1])<8)]
    if len(p) == 0: return np.nan
    return (np.percentile(p[:,0],99)-np.percentile(p[:,0],1) + np.percentile(p[:,1],99)-np.percentile(p[:,1],1))/4
rows=[]
for z in np.arange(23.0, 101.0, 1.0):
    a, b = hw(mesh, z), hw(mod, z); rows.append((z,a,b,b-a))
    print(f"{z:5.1f}  mesh {a:5.2f}  model {b:5.2f}  diff {b-a:+5.2f}")
d=np.array([r[3] for r in rows]); d=d[~np.isnan(d)]
print(f"half-width diff: median {np.median(d):+.2f} m, mean |d| {np.mean(np.abs(d)):.2f} m, 90% |d| < {np.percentile(np.abs(d),90):.2f} m")
