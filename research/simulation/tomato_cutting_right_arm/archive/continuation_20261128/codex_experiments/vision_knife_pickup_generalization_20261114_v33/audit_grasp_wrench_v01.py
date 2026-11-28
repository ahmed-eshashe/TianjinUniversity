"""Point-contact Coulomb-cone gravity feasibility; diagnostic, not a solver replacement."""
from pathlib import Path
import json,numpy as np
from scipy.spatial.transform import Rotation
from scipy.optimize import linprog
from pxr import Usd,UsdPhysics
W=Path(__file__).resolve().parent;rows=[]
for case in ['v13_teacher01/medium','v13_teacher01/opposite','v13_teacher_matrix/train_wide_face0_00','v13_teacher_matrix/train_wide_face180_00','v13_teacher_matrix/train_medium_face180_00','v36_filtered_readiness_fine_teacher/train_medium_face180_00','v46_preserve_established_grip_teacher/train_medium_face180_00']:
 p=W/'datasets'/case;fn=p/'before_lift.json' if 'matrix/train_medium' in case else p/'balanced_before_lift.json'
 if not fn.exists():continue
 a=json.loads(fn.read_text());cfg=json.loads((p/'configuration.json').read_text())['args'];s=Usd.Stage.Open(cfg['scene']);mass=UsdPhysics.MassAPI(s.GetPrimAtPath('/dual_ar5_o6/MountedKnife'));kg=mass.GetMassAttr().Get();pose=np.array(a['knife_pose']);R=Rotation.from_quat(pose[3:]).as_matrix();com=R@np.array(mass.GetCenterOfMassAttr().Get())+pose[:3];cs=[c for c in a['contacts'] if c['force_N']>.05];columns=[];groups=[]
 for c in cs:
  n=-np.array(c['normal']);n/=np.linalg.norm(n);ref=np.array([1.,0,0]) if abs(n[0])<.8 else np.array([0.,1,0]);u=np.cross(n,ref);u/=np.linalg.norm(u);v=np.cross(n,u);r=np.array(c['point'])-com;start=len(columns)
  for theta in np.arange(16)*2*np.pi/16:
   force=n+.6*(u*np.cos(theta)+v*np.sin(theta));columns.append(np.r_[force,np.cross(r,force)/.05])
  groups.append((c['part'],list(range(start,len(columns)))))
 A=np.array(columns).T;target=np.array([0,0,kg*9.81,0,0,0]);lp=linprog(np.ones(len(columns)),A_eq=A,b_eq=target,bounds=(0,None),method='highs');forces=[]
 if lp.success:
  forces=[dict(part=part,min_solution_normal_N=float(lp.x[ids].sum())) for part,ids in groups]
 row=dict(case=case,feasible=bool(lp.success),status=lp.message,minimum_total_normal_N=float(lp.fun) if lp.success else None,contacts=forces,measured_normal_N=[dict(part=c['part'],force=c['force_N']) for c in cs],assumptions='Independent point contacts; mu0.6; no friction-patch torsional moment; no actuator torque constraint. Diagnostic only.');rows.append(row);print(case,row['feasible'],row['minimum_total_normal_N'],forces,flush=True)
(W/'reports/grasp_wrench_v01.json').write_text(json.dumps(rows,indent=2))
