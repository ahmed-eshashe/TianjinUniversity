from recruitment_screen import *
from retention_pressure_force_check import check
from fast_full_geometry import GeometryCache
from itertools import product
prior=json.loads((P/'checkpoint_wrist_03/checkpoint_hold_result.json').read_text());state=prior['last'];K=mat(state['knife_pose']);native_board=dict(knife_pose=state['knife_pose'],contacts=prior['samples'][-1]['board_contacts']);plan=json.loads((P/'counter_wrist_prefix4_preflight.json').read_text());assert plan['passed'];g=GeometryCache();rows=[];envelope=[];bias0=np.array(plan['command_bias'])
for i,n in enumerate(plan['samples']):
 X=np.linalg.inv(K)@np.array(n['hand_world']);candidate=dict(cutting_pose=K.tolist(),joint_rad=n['contact_q'],hand_rotation_in_knife=X[:3,:3].tolist(),hand_root_in_knife_m=X[:3,3].tolist());f=check(candidate,native_board)[0];rows.append(dict(index=i,passed=f['feasible'],force=f))
 if i%4==0:
  for bits in product([0,1],repeat=3):
   bias=bias0.copy()
   for j,b in zip([1,2,3],bits):bias[j]=0 if b==0 else bias0[j]+.01
   command=np.minimum(np.array(n['contact_q'])+bias,caps);geo=g.check(n['arm_q'],command,K);ok=bool(not geo['self_intersections'] and not geo['knife_nonhand_intersections'] and geo['board_gap_m']>.003 and geo['blade_gap_m']>.002);envelope.append(dict(index=i,bits=bits,passed=ok,geometry=geo))
report=dict(passed=all(x['passed'] for x in rows+envelope),force=rows,unloading_geometry=envelope,scope='Offline only, live native guards andqualification mandatory');(P/'counter_prefix_force_envelope_audit.json').write_text(json.dumps(report,indent=2));print(report['passed'],len(rows),len(envelope))
