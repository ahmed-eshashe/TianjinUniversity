from contact_control import *
from wrench_model import build,CAPS,STIFF
from scipy.optimize import linprog
from scipy.spatial.transform import Rotation
c=json.loads((P/'margin_route_v4_nodes.json').read_text())['samples'][-1]['candidate'];rows=[]
for angle in range(-90,91,5):
 K=np.array(c['cutting_pose']);K[:3,:3]=K[:3,:3]@Rotation.from_euler('x',angle,degrees=True).as_matrix();cc=dict(c,cutting_pose=K.tolist());b=build(m,cc,threshold=.0001);A,T,PG,g,q=b['A'],b['T'],b['P']@b['G'],b['g'],b['q'];hi=np.minimum(CAPS,STIFF*(limits[:,1]-q));lo=np.maximum(-CAPS,STIFF*(limits[:,0]-q));hi[1]=min(hi[1],10*(.315-q[1]));hi[2:4]=np.minimum(hi[2:4],3*(np.minimum(1.45,q[2:4]+.1)-q[2:4]));lo[1:4]=np.maximum(lo[1:4],0);lo[4]=max(lo[4],-.028*3);hi[4]=min(hi[4],0);mins=np.array([.35,.5,.5,.5,.6,0]);caps=np.array([4,8,4,4,.85,4]);lp=linprog(np.ones(A.shape[1]),A_eq=A,b_eq=-np.r_[g,[0,0,0]],A_ub=np.r_[T,-T,PG,-PG],b_ub=np.r_[hi,-lo,caps,-mins],bounds=(0,None),method='highs');r=dict(additional_local_x_roll_deg=angle,feasible=bool(lp.success))
 if lp.success:r.update(normal_N=(PG@lp.x).tolist(),preload_rad=(T@lp.x/STIFF).tolist())
 rows.append(r);print(angle,r['feasible'],flush=True)
(P/'final_air_orientation_search.json').write_text(json.dumps(dict(samples=rows,blade_extent_local_m=np.ptp(np.concatenate(m.blade),axis=0).tolist(),original_knife_rotation=c['cutting_pose'],scope='Offline final-grip gravity direction search with existing controller force/command limits; no IK/clearance/lift transition proof, no live changes.'),indent=2))
