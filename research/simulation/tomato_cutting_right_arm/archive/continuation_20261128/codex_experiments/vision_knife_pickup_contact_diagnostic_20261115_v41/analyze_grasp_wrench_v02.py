from pathlib import Path
import numpy as np,json
from scipy.optimize import linprog
from scipy.spatial.transform import Rotation
w=Path('.');p=w/'datasets/tripod_teacher01/train_medium_face180_00';r=json.loads((p/'balanced_before_lift.json').read_text());R=Rotation.from_quat(r['knife_pose'][3:]).as_matrix();com=np.array(json.loads((w/'reports/load_transfer_reference_audit.json').read_text())['center_of_mass_local_m']);parts=['thumb','index','middle'];points=[];normals=[]
for part in parts:
 c=[x for x in r['contacts'] if x['part']==part];f=[x['force_N'] for x in c];pt=np.average([x['point'] for x in c],axis=0,weights=f);n=np.average([x['normal'] for x in c],axis=0,weights=f);n/=np.linalg.norm(n);points.append(R.T@(pt-np.array(r['knife_pose'][:3])));normals.append(R.T@n)
print('points',points,'normals',normals,'COM',com)
rows=[]
for shift in [0,-.004,-.008,-.010,-.012]:
 ws=[];normalrows=np.zeros((3,24))
 for i,(pt,n) in enumerate(zip(points,normals)):
  n=-n;t=np.cross(n,[1,0,0]);t/=np.linalg.norm(t);u=np.cross(n,t)
  for j,theta in enumerate(np.linspace(0,2*np.pi,8,endpoint=False)):
   f=n+.6*(np.cos(theta)*t+np.sin(theta)*u);ws.append(np.r_[f,np.cross(pt+[shift,0,0]-com,f)]);normalrows[i,8*i+j]=1
 sol=linprog(np.ones(24),A_eq=np.array(ws).T,b_eq=np.r_[R.T@np.array([0,0,.197561815*9.81]),[0,0,0]],A_ub=normalrows,b_ub=[6.5,7.,7.],bounds=(0,None),method='highs');row=dict(shift_m=shift,feasible=bool(sol.success),normal_forces=normalrows@sol.x if sol.success else None);rows.append({k:v.tolist() if hasattr(v,'tolist') else v for k,v in row.items()});print(rows[-1])
(w/'reports/grasp_wrench_feasibility_v02.json').write_text(json.dumps(dict(scope='Quasistatic point-contact feasibility estimate from recorded contact normals; not a native stability test',points_local=[x.tolist() for x in points],center_of_mass=com.tolist(),rows=rows),indent=2))
