import sys, numpy as np, trimesh, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
m = trimesh.load(sys.argv[1], force="mesh")  # tmp/tower_mesh.stl, mm, aligned, z from ground
out = sys.argv[2]
zs = [float(z) for z in sys.argv[3].split(",")]
fig, axs = plt.subplots(2, (len(zs)+1)//2, figsize=(4*((len(zs)+1)//2), 8))
for ax, z in zip(axs.flat, zs):
    from trimesh.intersections import mesh_plane
    segs = mesh_plane(m, [0,0,1], [0,0,z*1000])/1000
    ax.set_title(f"z={z} m"); ax.set_aspect("equal"); ax.grid(True, lw=0.3)
    from matplotlib.collections import LineCollection
    ax.add_collection(LineCollection(segs[:,:,:2], colors="k", lw=0.6))
    ax.set_xlim(-8,8); ax.set_ylim(-8,8)
plt.tight_layout(); plt.savefig(out, dpi=80)
