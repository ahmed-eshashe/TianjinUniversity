"""Read-only verification of adaptive thumb target and acquisition command bounds."""
import json,sys
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;N=P/sys.argv[1]
r=json.loads((N/'recruitment_result.json').read_text());rows=r['samples'];plan=json.loads((N/'live_recruitment_plan.json').read_text());ids=json.loads((N/'joint_names.json').read_text())['actor_indices'][7:];goals=np.array([x['thumb_goal_N'] for x in rows]);commands=np.array([x['target_q'] for x in rows])[:,ids];ceiling=np.array(plan['ceiling_hand_q'])
checks=dict(target_within_experimental_range=bool(np.all((goals>=.6-1e-9)&(goals<=2.+1e-9))),target_rate_within_025_N_per_control=bool(np.max(np.abs(np.diff(goals)),initial=0.)<=.02500001),commands_within_preflight_envelope=bool(np.all(commands<=ceiling+1e-6)),thumb_original_pitch_cap=bool(np.all(commands[:,1]<=.3150001)))
report=dict(checks=checks,passed=all(checks.values()),minimum_thumb_target_N=float(goals.min()),maximum_thumb_target_N=float(goals.max()),maximum_target_step_N=float(np.max(np.abs(np.diff(goals)),initial=0.)),native_stage_passed=r['passed'],firm_grip_qualified=False)
(P/('THUMB_BALANCE_VALIDATION_'+N.name+'.json')).write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2));assert report['passed']
