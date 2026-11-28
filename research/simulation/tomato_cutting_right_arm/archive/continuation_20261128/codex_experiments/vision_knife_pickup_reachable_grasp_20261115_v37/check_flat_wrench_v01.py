from pathlib import Path
import json,numpy as np
from scipy.optimize import linprog
from scipy.spatial.transform import Rotation
w=Path('.');com=np.array(json.loads((w/'reports/load_transfer_reference_audit.json').read_text())['center_of_mass_local_m']);sample=json.loads((w/'datasets/tripod_teacher01/train_medium_face180_00/balanced_before_lift.json').read_text());R=Rotation.from_quat(sample['knife_pose'][3:]).as_matrix();rows=[]
for candidate in json.loads((w/'reports/flat_sides_screen_v01.json').read_text()):
 normalrows=np.zeros((3,36));ws=[]
 for i,target in enumerate(candidate['targets']):
  pt=np.array(target['point']);n=-np.array(target['normal']);t=np.cross(n,[1,0,0]);t/=np.linalg.norm(t);u=np.cross(n,t)
  for j,theta in enumerate(np.linspace(0,2*np.pi,12,endpoint=False)):
   f=n+.6*(np.cos(theta)*t+np.sin(theta)*u);ws.append(np.r_[f,np.cross(pt-com,f)]);normalrows[i,12*i+j]=1
 sol=linprog(np.ones(36),A_eq=np.array(ws).T,b_eq=np.r_[R.T@np.array([0,0,.197561815*9.81]),[0,0,0]],A_ub=normalrows,b_ub=[6.3,6,5],bounds=(0,None),method='highs');row=dict(zheight=candidate['zheight'],geometry_pass=candidate['pass_screen'],wrench_feasible=bool(sol.success),minimum_normal_N=(normalrows@sol.x).tolist() if sol.success else None);rows.append(row);print(row)
(w/'reports/flat_side_wrench_v01.json').write_text(json.dumps(rows,indent=2))
