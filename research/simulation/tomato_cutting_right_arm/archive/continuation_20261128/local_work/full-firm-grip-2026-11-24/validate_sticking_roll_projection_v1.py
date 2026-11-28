import json,sys,numpy as np
from pathlib import Path
P=Path(__file__).resolve().parent;N=P/sys.argv[1];r=json.loads((N/'sticking_roll_result.json').read_text());rows=r['samples'];plan=json.loads((N/'live_sticking_roll_plan.json').read_text());ids=json.loads((N/'joint_names.json').read_text())['actor_indices'];checks={'reference_slew':True,'root_residuals':True,'closing_directions':True,'target_composition':True,'authored_contact_reference':True};maximum_delta=0.
for i,row in enumerate(rows):
 contact=np.array(row['contact_reference_rad']);authored=np.array(row['authored_contact_rad']);maximum_delta=max(maximum_delta,float(np.max(abs(contact-authored))));u=row['path_fraction']/plan['samples'][-1]['path_fraction']*40;j=min(int(u),39);f=u-j;expected=(1-f)*np.array(plan['samples'][j]['contact_q'])+f*np.array(plan['samples'][j+1]['contact_q']);checks['authored_contact_reference']&=bool(np.max(abs(authored-expected))<1e-10);checks['target_composition']&=bool(np.max(abs(contact+row['bias_rad']-np.array(row['target_q'])[ids[7:]]))<2e-7)
 if i:checks['reference_slew']&=bool(np.max(abs(contact-np.array(rows[i-1]['contact_reference_rad'])))<=.000500001)
 projection=row['measured_contact_projection']
 if projection is not None:
  checks['root_residuals']&=bool(projection['passed'] and all(abs(x['residual_m'])<5e-6 for x in projection['records']));checks['closing_directions']&=all(x['closing_sign']==1 for x in projection['records'])
report=dict(passed=all(checks.values()),checks=checks,maximum_measured_minus_authored_contact_rad=maximum_delta,native_stage_passed=r['passed'],firm_grip_qualified=False,scope='Recorded contact-reference, command-composition and rate audit only; no standalone grip proof')
(P/(N.name+'_live_projection_validation.json')).write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
