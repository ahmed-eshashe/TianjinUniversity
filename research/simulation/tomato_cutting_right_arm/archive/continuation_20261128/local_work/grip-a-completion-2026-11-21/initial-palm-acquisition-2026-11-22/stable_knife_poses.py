"""Enumerate convex-hull support planes whose support polygon contains knife COM."""
import json,numpy as np
from scipy.optimize import linprog
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation
from cooked_model import Model,R
m=Model();v=np.concatenate(m.handle+m.blade);h=ConvexHull(v);eq=np.unique(np.round(h.equations,10),axis=0);results=[]
for normal in eq:
 n=normal[:3];n/=np.linalg.norm(n);d=-max(v@n);ids=np.flatnonzero(abs(v@n+d)<1e-7);verts=v[ids];project=m.com-n*(m.com@n+d);sol=linprog(np.zeros(len(ids)),A_eq=np.r_[verts.T,np.ones((1,len(ids)))],b_eq=np.r_[project,1],bounds=(0,None),method='highs')
 if not sol.success:continue
 rot=Rotation.align_vectors(np.array([[0.,0.,-1.]]),n[None])[0].as_matrix();yaw=np.arctan2(rot[1,0],rot[0,0]);rot=Rotation.from_euler('z',np.pi/2-yaw).as_matrix()@rot;support=verts@rot.T;com=rot@m.com;h2=ConvexHull(support[:,:2]);margin=-max(h2.equations[:,:2]@com[:2]+h2.equations[:,2]);row=dict(index=len(results),outward_support_normal_local=n.tolist(),rotation=rot.tolist(),support_vertices_local=verts.tolist(),static_com_support_margin_m=float(margin));results.append(row)
(R/'stable_rest_orientations.json').write_text(json.dumps(dict(scope='Rigid geometric static support only; friction, settling and acquisition remain unvalidated.',orientations=results),indent=2));print([(x['index'],x['outward_support_normal_local'],x['static_com_support_margin_m']) for x in results])
