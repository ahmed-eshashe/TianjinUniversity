from recruitment_screen import *
sys.path.insert(0,str(D))
from full_geometry import full_check
nodes=json.loads((P/'wrapped_seating_endpoint_search.json').read_text())[4:5];seed=arm0.copy();rows=[]
for i,n in enumerate(nodes):
 if not n['partial_fit']:break
 seed=np.array(n['arm_q']);K=np.array(n['cutting_pose']);X=np.eye(4);X[:3,:3]=n['hand_rotation_in_knife'];X[:3,3]=n['hand_root_in_knife_m'];H=K@X;q=np.array(n['joint_rad']);seed,pe,re=m.hand.kin.solve(H[:3,3]+H[:3,:3]@np.array([0,0,.065]),H[:3,:3],seed);r=full_check(seed,q,K);r.update(index=i,arm_q=seed.tolist(),ik_position_error_m=pe,ik_rotation_error_rad=re);r['passed']=bool(r['passed'] and pe<.0003 and re<.003 and abs(seed[5])<=.9 and seed[1]<=1.9 and np.all(seed>=m.hand.kin.lower) and np.all(seed<=m.hand.kin.upper));rows.append(r);(P/'wrapped_endpoint_4_full_geometry.json').write_text(json.dumps(rows,indent=2));print(i,r['passed'],pe,re,r['self_intersections'],r['knife_nonhand_intersections'],r['handle_overlap_m'],flush=True)
 if not r['passed']:break
