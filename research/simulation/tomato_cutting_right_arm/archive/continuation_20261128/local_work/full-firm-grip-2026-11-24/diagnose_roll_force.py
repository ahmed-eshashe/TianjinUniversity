from recruitment_screen import *
from wrench_model import build,CAPS,STIFF
from scipy.optimize import linprog
c=json.loads((P/'connection_screen13_native_recruitment_10.json').read_text())['samples'][1];b=build(m,c,threshold=.0001);K=np.array(c['cutting_pose']);v=np.concatenate(m.handle+m.blade);w=v@K[:3,:3].T+K[:3,3];n=K[:3,:3].T@np.array([0,0,1.]);tx=K[:3,:3].T@np.array([1,0,0.]);ty=K[:3,:3].T@np.array([0,1,0.]);fs=[n+.6*(np.cos(a)*tx+np.sin(a)*ty) for a in np.arange(8)*np.pi/4];low=np.flatnonzero(w[:,2]<=w[:,2].min()+1e-7);BB=np.array([np.r_[f,np.cross(v[i]-m.com,f)] for i in low for f in fs]).T;A=np.c_[b['A'],BB];T=np.c_[b['T'],np.zeros((6,BB.shape[1]))];PG=np.c_[b['P']@b['G'],np.zeros((6,BB.shape[1]))];br=np.r_[np.zeros(b['A'].shape[1]),np.ones(BB.shape[1])];rows=[]
for name,motor,force,minforce,bmin in [('physical',True,True,.31,.65),('no_motor_bounds',False,True,.31,.65),('no_force_caps',False,False,.31,.65),('no_board_min',True,True,.31,0.),('no_finger_min',True,True,0.,0.)]:
 U=[br,-br,-PG[1:]];rhs=[4.,-bmin, -np.ones(5)*minforce]
 U=[br[None],-br[None],-PG[1:]];rhs=[np.array([4.,-bmin]), -np.ones(5)*minforce]
 if motor:U.extend([T,-T]);rhs.extend([CAPS,CAPS])
 if force:U.append(PG);rhs.append(np.array([4,8,4,4,4,4]))
 sol=linprog(np.ones(A.shape[1]),A_eq=A,b_eq=-np.r_[b['g'],[0,0,0]],A_ub=np.concatenate(U),b_ub=np.concatenate(rhs),bounds=(0,None),method='highs');r=dict(name=name,feasible=bool(sol.success));
 if sol.success:r.update(loads=(PG@sol.x).tolist(),torque=(T@sol.x).tolist(),board=float(br@sol.x))
 rows.append(r)
print(rows);(P/'roll_force_diagnosis.json').write_text(json.dumps(dict(diagnostic_only=True,board_vertex_count=len(low),cases=rows),indent=2))
