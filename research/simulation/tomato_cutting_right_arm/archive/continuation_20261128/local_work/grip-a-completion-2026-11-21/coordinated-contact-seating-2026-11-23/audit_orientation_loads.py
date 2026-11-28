from contact_control import *
n=P.parent/'ring-supported-handover-2026-11-22/native_handover_03';state=json.loads((n/'palm_measured_start.json').read_text());ids=json.loads((n/'joint_names.json').read_text())['actor_indices'];route=json.loads((n/'palm_live_route.json').read_text())['samples'];bias=np.array(state['target_q'])[ids[7:]]-route[0]['candidate']['joint_rad'];source=json.loads((P/'orientation_replay.json').read_text());assert source['passed'];rows=[]
for s in source['samples']:
 c=s['candidate'];cmd=np.array(c['joint_rad'])+bias;cmd[1]=min(.315,cmd[1]);r=command_clearance(c,cmd);signs=closing_signs(c);r.update(source_sample=s['source_sample'],signs=signs);r['passed']=bool(r['passed'] and [x['closing_sign'] for x in signs]==[1,1,1,-1]);rows.append(r)
(P/'orientation_loaded_audit.json').write_text(json.dumps(dict(samples=rows,passed=all(x['passed'] for x in rows)),indent=2));print('Loaded orientation targets:',len(rows),'passed:',sum(x['passed'] for x in rows))
