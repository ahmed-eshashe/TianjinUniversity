from fast_full_geometry import *
from audit_connection_margin import check
n=P/'checkpoint_inward_05';s=json.loads((n/'checkpoint_hold_result.json').read_text())['last'];K=mat(s['knife_pose']);path=json.loads((n/'live_inward_plan.json').read_text());bias=np.array(s['target_q'])[ids[:7]]-np.array(path['samples'][0]['arm_q']);g=GeometryCache();rows=[]
for i,node in enumerate(path['samples']):
 X=np.linalg.inv(K)@np.array(node['hand_world']);c=dict(cutting_pose=K.tolist(),joint_rad=node['contact_q'],hand_rotation_in_knife=X[:3,:3].tolist(),hand_root_in_knife_m=X[:3,3].tolist());f=check(c)[0];loaded=g.check(np.array(node['arm_q'])+bias,np.array(node['hand_command']),K);ok=f['feasible'] and not loaded['self_intersections'] and not loaded['knife_nonhand_intersections'] and loaded['board_gap_m']>.003 and loaded['blade_gap_m']>.002;rows.append(dict(index=i,passed=bool(ok),force=f,loaded=loaded));print(i,ok,f['feasible'],loaded,flush=True)
 if not ok:break
(P/'checkpoint05_preflight_diagnosis.json').write_text(json.dumps(rows,indent=2))
