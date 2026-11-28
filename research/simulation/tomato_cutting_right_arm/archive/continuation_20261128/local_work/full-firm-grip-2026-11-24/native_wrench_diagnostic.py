"""Offline equilibrium diagnostic only; no motor model or execution authorization."""
from recruitment_screen import *
from scipy.optimize import linprog
s=json.loads((P/'rotation_diagnostic_snapshot.json').read_text());K=mat(s['knife_pose']);com=K[:3,:3]@m.com+K[:3,3];parts=['thumb','index','middle','ring','pinky','board'];columns=[];groups=[]
for ct in s['contacts']+[dict(ct,part='board') for ct in s['board_contacts']]:
 if ct['part'] not in parts or ct['force_N']<=1e-6:continue
 n=np.array(ct['normal']);n/=np.linalg.norm(n);n=n if ct['part']=='board' else -n;u=np.cross(n,np.eye(3)[np.argmin(abs(n))]);u/=np.linalg.norm(u);v=np.cross(n,u)
 for a in np.arange(8)*np.pi/4:
  force=n+.6*(np.cos(a)*u+np.sin(a)*v);columns.append(np.r_[force,np.cross(np.array(ct['point'])-com,force)]);groups.append(parts.index(ct['part']))
A=np.array(columns).T;G=np.zeros((6,len(columns)))
for j,i in enumerate(groups):G[i,j]=1
rhs=np.r_[[0,0,m.mass*9.81],[0,0,0]];low=np.array([.6,.4,.4,.4,.4,.65]);high=np.array([8,4,4,4,4,4]);rows=[]
for objective in ['minimum_total','minimum_board']:
 c=np.ones(len(columns)) if objective=='minimum_total' else G[5]+.001
 r=linprog(c,A_eq=A,b_eq=rhs,A_ub=np.r_[G,-G],b_ub=np.r_[high,-low],bounds=(0,None),method='highs');rows.append(dict(objective=objective,feasible=r.success,loads_N=dict(zip(parts,(G@r.x).tolist())) if r.success else None,message=r.message))
report=dict(scope='Measured contact-wrench diagnostic, no joint torque feasibility or native qualification claim',knife_mass_kg=m.mass,samples=rows);(P/'native_wrench_diagnostic.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
