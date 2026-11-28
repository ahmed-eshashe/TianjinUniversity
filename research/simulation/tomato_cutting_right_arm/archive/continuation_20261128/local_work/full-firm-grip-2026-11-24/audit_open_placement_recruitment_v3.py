from recruitment_screen import *
from fast_full_geometry import GeometryCache
from plan_recruitment_v5 import plan
from copy import deepcopy
source=json.loads((P/'native_recruitment_13/open_reach_result.json').read_text())['last'];placements=json.loads((P/'open_placement_clearance_v3_screen.json').read_text())['samples'];g=GeometryCache();results=[]
for entry in placements:
 if not entry['passed']:continue
 C=entry['result'];s=deepcopy(source);H=np.array(C['raised_hand_world']);K=np.array(C['knife_reference']);X=np.linalg.inv(K)@H;s['hand_pose']=np.r_[H[:3,3],Rotation.from_matrix(H[:3,:3]).as_quat()].tolist();q=np.array(C['contact_hand_q']);q[4:]+=.016;arm=np.array(C['raised_arm_q']);actual=np.array(s['q']);target=np.array(s['target_q']);actual[ids[:7]]=arm;target[ids[:7]]=arm;actual[ids[7:]]=q;target[ids[7:]]=q;s['q']=actual.tolist();s['target_q']=target.tolist();rows=[]
 try:
  for yaw in np.linspace(q[0],1.24,71):
   z=q.copy();z[0]=yaw;a=g.check(arm,z,K);gap,body=digit_gap(X[:3,:3],X[:3,3],z,'thumb');ok=bool(not a['self_intersections'] and not a['knife_nonhand_intersections'] and a['board_gap_m']>.003 and a['blade_gap_m']>.002 and gap>.001);rows.append(dict(yaw_rad=yaw,passed=ok,geometry=a,thumb_gap_m=gap))
  s['target_q'][ids[7]]=1.24;r=plan(s,ids,np.array(C['contact_hand_q'])[4:]+.04);gap=m.audit(X[:3,:3],X[:3,3],np.array(r['contact_hand_q']))['right_rh_hand_base_link']['handle']['distance_m'];result=dict(beta=entry['beta'],raise_m=entry['raise_m'],passed=all(x['passed'] for x in rows) and r['passed'],yaw_samples=rows,recruitment=r,predicted_state=s,palm_gap_m=gap)
 except Exception as e:result=dict(beta=entry['beta'],raise_m=entry['raise_m'],passed=False,error=repr(e))
 results.append(result);print('RECRUIT_CLEARANCE',result['beta'],result['raise_m'],result['passed'],result.get('palm_gap_m'),result.get('error'),flush=True);(P/'open_placement_recruitment_v3_audit.json').write_text(json.dumps(dict(samples=results,scope='Offline geometry only; no native qualification'),indent=2))
