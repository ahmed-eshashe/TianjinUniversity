from recruitment_screen import *
from fast_full_geometry import GeometryCache
N=P/'checkpoint_onboard_roll_04';records=[json.loads(l) for l in (N/'onboard_roll_progress.jsonl').read_text().splitlines()];plan=json.loads((N/'live_roll_plan.json').read_text());prior=json.loads((N/'roll_load_result.json').read_text());bias=np.array(prior['last']['target_q'])[ids[:7]]-np.array(plan['samples'][0]['candidate']['arm_q']);g=GeometryCache();rows=[]
for idx in np.linspace(0,len(records)-1,8,dtype=int):
 s=records[idx];H=np.array(s['feedback_correction']['hand_world']);K=mat(s['knife_pose']);hand=np.array(s['target_q'])[ids[7:]];seed=np.array(s['target_q'])[ids[:7]];solved,pe,re=m.hand.kin.solve(H[:3,3]+H[:3,:3]@np.array([0,0,.065]),H[:3,:3],seed)
 for f in np.linspace(1,0,61):
  arm=solved+f*bias;a=g.check(arm,hand,K);ok=bool(pe<.0003 and re<.003 and abs(arm[5])<=.9 and arm[1]<=1.9 and np.all(arm>=m.hand.kin.lower) and np.all(arm<=m.hand.kin.upper) and np.max(abs(arm-seed))<=.04 and not a['self_intersections'] and not a['knife_nonhand_intersections'] and a['board_gap_m']>.003 and a['blade_gap_m']>.002);rows.append(dict(index=int(idx),fraction=float(f),passed=ok,geometry=a));seed=arm
 print('BIAS_UNWIND',int(idx),ok,flush=True)
result=dict(passed=len(rows)==488 and all(r['passed'] for r in rows),initial_bias_rad=bias.tolist(),maximum_joint_bias_step_rad=float(abs(bias).max()/60),samples=rows,scope='Offline removal of temporary handover joint offset over3s; original IK/motion/safety/physics unchanged. Native validation required');(P/'arm_bias_unwind_geometry_audit.json').write_text(json.dumps(result,indent=2));print('RESULT',result['passed'])
