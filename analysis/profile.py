import sys, numpy as np, trimesh
from trimesh.intersections import mesh_plane
m = trimesh.load(sys.argv[1], force="mesh")
z0,z1,dz = map(float, sys.argv[2:5])
for z in np.arange(z0,z1,dz):
    s = mesh_plane(m,[0,0,1],[0,0,z*1000])
    if len(s)==0: print(f"{z:6.2f} -"); continue
    p = s.reshape(-1,3)[:,:2]/1000
    p = p[(np.abs(p[:,0])<9)&(np.abs(p[:,1])<9)]
    if len(p)==0: print(f"{z:6.2f} -"); continue
    r = np.hypot(*p.T)
    # half-widths: along x, y; and min radius (inner fit) along diagonal
    diag = np.abs(p@np.array([1,1])/np.sqrt(2))
    print(f"{z:6.2f}  x:{p[:,0].min():6.2f}..{p[:,0].max():5.2f}  y:{p[:,1].min():6.2f}..{p[:,1].max():5.2f}  diag:{diag.max():5.2f}  rmax:{r.max():5.2f}")
