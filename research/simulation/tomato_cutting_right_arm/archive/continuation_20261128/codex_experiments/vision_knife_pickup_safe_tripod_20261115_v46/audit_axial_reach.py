exec(open('audit_reach.py').read().split('for p in paths:')[0])
p=paths[0];pred=json.loads(p.read_text());base=np.array(pred['base_hand_target_world']);axis=np.diff(np.array(pred['landmarks_world']),axis=0)[0];axis[2]=0;axis/=np.linalg.norm(axis);row=json.loads((W/'grasp_candidate_v10.json').read_text());T=base@np.array(json.loads((W/'reachable_tripod_calibration_v01.json').read_text())['base_hand_to_alternative_hand']);print('axis',axis)
for shift in [0,.01,-.01,.02,-.02,.03,-.03]:
 t=T.copy();t[:3,3]+=shift*axis;results=[]
 for z in [0,.045,.08]:
  q,pe,re=k.solve(t[:3,3]+[0,0,z]+t[:3,:3]@PALM_OFFSET,t[:3,:3],seed);results.append([pe,re,q[3]])
 print(shift,results,flush=True)
