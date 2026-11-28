from reconstruct import *
from bridge import interpolated
raw=dict(candidate);k=np.array(raw['cutting_pose']);k[2,3]-=out['knife_board_minimum_z'];raw['cutting_pose']=k.tolist();start=refit(raw);v=validate(start,arm);v['projection_joint_delta_rad']=(np.array(start['joint_rad'])-hand).tolist();v['knife_grounding_adjustment_m']=-out['knife_board_minimum_z'];(P/'planning_projection.json').write_text(json.dumps(v,indent=2));print('projection',v['passed'],v['projection_joint_delta_rad'],flush=True)
if not v['passed']:sys.exit(2)
rows=[v];seed=v['audit']['arm_q']
for f in np.linspace(0,1,25)[1:]:
 c=interpolated(start,target,f);r=validate(c,seed)
 if not r['passed']:c=refit(c);r=validate(c,seed)
 r['fraction']=float(f);rows.append(r);print(f,r['passed'],r['audit'].get('actual_palm_gap_m'),flush=True);(P/'bridge_plan.json').write_text(json.dumps(dict(samples=rows,complete=False,native_validated=False),indent=2))
 if not r['passed']:break
 seed=r['audit']['arm_q']
d=json.loads((P/'bridge_plan.json').read_text());d['complete']=len(rows)==25 and all(x['passed'] for x in rows);(P/'bridge_plan.json').write_text(json.dumps(d,indent=2))
