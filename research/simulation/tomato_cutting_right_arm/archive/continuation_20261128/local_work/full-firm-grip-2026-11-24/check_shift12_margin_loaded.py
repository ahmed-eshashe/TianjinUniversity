from recruitment_screen import *
sys.path.insert(0,str(D));from full_geometry import full_check
c=json.loads((P/'wrapped_seating_shift12.json').read_text())[0];K=np.array(c['cutting_pose']);R=np.array(c['hand_rotation_in_knife']);t=np.array(c['hand_root_in_knife_m']);rows=[]
for f in json.loads((P/'shift12_margin_force_check.json').read_text()):
 assert f['feasible'];q=np.array(f['command']);a=full_check(np.array(c['arm_q']),q,K);audit=m.audit(R,t,q);bodies={x['body'] for x in f['contacts']};unexpected=[n for n,x in audit.items() if x['handle_overlap_radius_m']>1e-6 and n not in bodies];ok=not a['self_intersections'] and not a['knife_nonhand_intersections'] and a['board_gap_m']>.003 and a['blade_gap_m']>.002 and not unexpected;rows.append(dict(on_board=f['on_board'],passed=bool(ok),geometry=a,unexpected_handle_intersections=unexpected,command=q.tolist(),part_loads_N=f['loads_N']))
(P/'shift12_margin_loaded_geometry.json').write_text(json.dumps(rows,indent=2));print([(r['on_board'],r['passed'],r['geometry']['board_gap_m'],r['geometry']['blade_gap_m']) for r in rows])
