"""Continuous unloaded thumb-yaw path before recruitment, offline only."""
from recruitment_screen import *
from fast_full_geometry import GeometryCache
from plan_recruitment_v5 import plan
G=GeometryCache();rows=[]
for yaw in np.linspace(cmd0[0],1.08,71):
 q=cmd0.copy();q[0]=yaw
 a=G.check(arm0,q,K);gap,body=digit_gap(rel[:3,:3],rel[:3,3],q,'thumb')
 ok=bool(not a['self_intersections'] and not a['knife_nonhand_intersections'] and a['board_gap_m']>.003 and a['blade_gap_m']>.002 and gap>.001) # Loaded support commands intentionally preload the existing ring/little contacts; thumb must remain clear.
 rows.append(dict(yaw_rad=float(yaw),thumb_handle_gap_m=gap,geometry=a,passed=ok))
 print('YAW',yaw,gap,ok,flush=True)
s=dict(state);s['target_q']=list(state['target_q']);s['target_q'][ids[7]]=1.08
ceiling=np.array(json.loads((N/'live_closure_plan.json').read_text())['contact_hand_q'])[4:]+.04
prepared=plan(s,ids,ceiling)
result=dict(passed=all(x['passed'] for x in rows) and prepared['passed'],samples=rows,recruitment=prepared,scope='Offline unloaded thumb relocation; native validation still required')
(P/'thumb_preposition_preflight_v2.json').write_text(json.dumps(result,indent=2));print('RESULT',result['passed'],flush=True)
