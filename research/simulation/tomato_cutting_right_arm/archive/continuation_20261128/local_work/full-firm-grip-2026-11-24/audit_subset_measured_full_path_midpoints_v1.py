from recruitment_screen import *
from scipy.spatial.transform import Slerp
from fast_full_geometry import GeometryCache
from subset_entry_force_check_v1 import check as subset_check
def check(c):return subset_check(c,required_parts=('thumb','index','middle','pinky'))
source=json.loads((P/'subset_measured_full_path_v1_preflight.json').read_text());assert source['passed'];nodes=source['samples'];g=GeometryCache();rows=[]
for i,(a,b) in enumerate(zip(nodes,nodes[1:])):
 K=(np.array(a['candidate']['cutting_pose'])+np.array(b['candidate']['cutting_pose']))/2;K[:3,:3]=Slerp([0,1],Rotation.from_matrix([np.array(a['candidate']['cutting_pose'])[:3,:3],np.array(b['candidate']['cutting_pose'])[:3,:3]]))(.5).as_matrix();H=(np.array(a['hand_world'])+np.array(b['hand_world']))/2;H[:3,:3]=Slerp([0,1],Rotation.from_matrix([np.array(a['hand_world'])[:3,:3],np.array(b['hand_world'])[:3,:3]]))(.5).as_matrix();X=np.linalg.inv(K)@H;q=(np.array(a['contact_q'])+np.array(b['contact_q']))/2;command=(np.array(a['force']['command'])+np.array(b['force']['command']))/2;arm,pe,re=m.hand.kin.solve(H[:3,3]+H[:3,:3]@np.array([0,0,.065]),H[:3,:3],np.array(a['candidate']['arm_q']));c=dict(joint_rad=q.tolist(),arm_q=arm.tolist(),hand_rotation_in_knife=X[:3,:3].tolist(),hand_root_in_knife_m=X[:3,3].tolist(),cutting_pose=K.tolist());geo=g.check(arm,q,K);loaded=g.check(arm,command,K)
 try:f=check(c)[0]
 except Exception as e:f=dict(feasible=False,opposition=None,error=repr(e))
 ok=bool(pe<.0003 and re<.003 and abs(arm[5])<=.9 and arm[1]<=1.9 and f['feasible'] and f['opposition']<-.5 and geo['passed'] and not loaded['self_intersections'] and not loaded['knife_nonhand_intersections'] and loaded['board_gap_m']>.003 and loaded['blade_gap_m']>.002);rows.append(dict(index=i,passed=ok,candidate=c,force=f,geometry=geo,loaded=loaded));print('DENSE_MIDPOINT',i,ok,flush=True)
 if not ok:break
(P/'subset_measured_full_path_v1_midpoints.json').write_text(json.dumps(dict(passed=len(rows)==258 and all(x['passed'] for x in rows),samples=rows,scope='Midpoint screening of interpolated nominal poses and loaded commands. No native or continuous-time certification.'),indent=2))
