from recruitment_screen import *
from palm_target_mu04_force_check import check
from fast_full_geometry import GeometryCache
from copy import deepcopy
base=json.loads((P/'staged_palm_preflight_v2.json').read_text())['samples'][-1]['candidate'];X=np.eye(4);X[:3,:3]=base['hand_rotation_in_knife'];X[:3,3]=base['hand_root_in_knife_m'];K0=np.array(base['cutting_pose']);q=np.array(base['joint_rad']);seed=np.array(base['arm_q']);verts=np.concatenate(m.handle+m.blade);g=GeometryCache();rows=[]
for degrees in [30,40,50,60,65,70,75,80,85,90,95,100,110]:
 K=K0.copy();K[:3,:3]=K0[:3,:3]@Rotation.from_euler('x',degrees-60,degrees=True).as_matrix();K[2,3]=board-min((verts@K[:3,:3].T)[:,2]);H=K@X;arm,pe,re=m.hand.kin.solve(H[:3,3]+H[:3,:3]@np.array([0,0,.065]),H[:3,:3],seed);c=deepcopy(base);c.update(cutting_pose=K.tolist(),arm_q=arm.tolist());row=dict(knife_roll_deg=degrees,passed=False,candidate=c)
 try:
  f=check(c);geo=g.check(arm,q,K);loaded=[g.check(arm,np.array(x['command']),K) if x['feasible'] else None for x in f];ok=bool(pe<.0003 and re<.003 and abs(arm[5])<=.9 and arm[1]<=1.9 and geo['passed'] and all(x['feasible'] and x['opposition']<-.5 for x in f) and all(x and not x['self_intersections'] and not x['knife_nonhand_intersections'] and x['board_gap_m']>.003 and x['blade_gap_m']>.002 for x in loaded));row.update(passed=ok,force=f,geometry=geo,loaded=loaded,ik_error_m=pe,ik_error_rad=re)
 except Exception as e:row['error']=repr(e)
 rows.append(row);print('PALM_ROLL_MARGIN',degrees,row['passed'],[x['feasible'] for x in row.get('force',[])],flush=True)
(P/'palm_target_roll_margin_screen.json').write_text(json.dumps(dict(samples=rows,scope='Offline wrist/knife endpoint alternatives; planningmu0.4, actual physics unchanged. No native proof or path yet.'),indent=2))
