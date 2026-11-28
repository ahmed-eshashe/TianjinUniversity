from pathlib import Path
ns={'__file__':str(Path('finalize_grasp_candidate.py').resolve())};exec(Path('finalize_grasp_candidate.py').read_text().split('candidates=[]')[0],ns)
json=ns['json'];np=ns['np'];m=ns['m'];gaps=ns['gaps'];K=ns['K'];W=Path(__file__).resolve().parent
from reach_kinematics import PALM_OFFSET
base=json.loads((W/'grasp_candidate_v06.json').read_text());rows=[]
for shift in [-.014,-.016,-.018,-.020]:
 H=np.array(base['hand_target_world']);H[:3,3]+=K[:3,:3]@np.array([shift,0,0]);qh=np.array(base['hand_joint_rad']);qh[3]=1.;pre=np.array(base['pre_hand_joint_rad']);pre[3]=.9
 gp=gaps(H,pre);closed=gaps(H,qh);routes=[];seed=np.array(base['q'])
 for dz in [.045,0,.012,.08]:
  HH=H.copy();HH[2,3]+=dz;seed,pe,re=m.kin.solve(HH[:3,3]+HH[:3,:3]@PALM_OFFSET,HH[:3,:3],seed);routes.append(dict(dz=dz,pe=pe,re=re))
 path=[]
 for u in np.linspace(0,1,21):
  qq=pre*(1-u)+qh*u;gg=gaps(H,qq);path.append(dict(board=min(x['board'] for x in gg.values()),blade=min(x['blade'] for x in gg.values())))
 passed=min(x['board'] for x in gp.values())>.0005 and min(x['blade'] for x in gp.values())>.002 and min(x['handle'] for x in gp.values())>.0005 and min(x['board'] for x in path)>.0005 and min(x['blade'] for x in path)>.002 and closed['right_rh_middle_distal']['handle']<-.001 and all(x['pe']<.0003 and x['re']<.003 for x in routes)
 row=dict(shift_m=shift,pass_screen=passed,hand_target_world=H.tolist(),hand_joint_rad=qh.tolist(),pre_hand_joint_rad=pre.tolist(),pre_gaps=gp,closed_gaps=closed,routes=routes,path=path);rows.append(row);print(shift,passed,'blade',min(x['blade'] for x in path),'board',min(x['board'] for x in path),'prehandle',min(x['handle'] for x in gp.values()),'route',routes,flush=True)
(W/'reports/tripod_screen_v02.json').write_text(json.dumps(rows,indent=2))
valid=[r for r in rows if r['pass_screen']];assert valid
row=min(valid,key=lambda r:abs(r['shift_m']+.018));g={**base,**row};H=np.array(g['hand_target_world']);A=np.linalg.inv(K)@H;g.update(hand_in_knife=A.tolist(),hand_from_knife=np.linalg.inv(A).tolist(),scope='Thumb/index/middle contact candidate; placement-only geometry screen, native retention unproven');seed,pe,re=m.kin.solve(H[:3,3]+H[:3,:3]@PALM_OFFSET,H[:3,:3],base['q']);g['q']=seed.tolist();g['arm_joint_rad']=seed.tolist();(W/'grasp_candidate_v08.json').write_text(json.dumps(g,indent=2));o=json.loads((W/'pinch_override_v06.json').read_text());o.update(grasp=str(W/'grasp_candidate_v08.json'),thumb_effort=.95,finger_effort=.25);(W/'tripod_override_v02.json').write_text(json.dumps(o,indent=2))
