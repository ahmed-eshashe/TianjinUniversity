from recruitment_screen import *
from plan_early_roll_robust import plan
source=P/'native_recruitment_13';s=json.loads((source/'recruitment_result.json').read_text());assert s['passed'];state=s['last'];r=plan(state,ids,dict(knife_pose=state['knife_pose'],contacts=s['samples'][-1]['board_contacts']));(P/'plan_early_roll_robust_native13.json').write_text(json.dumps(r,indent=2));print('RESULT',r['passed'])
