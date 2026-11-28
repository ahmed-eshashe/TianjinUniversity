import json
from cooked_model import R
from thumb_slide_planner import ThumbSlidePlanner
p=json.loads((R/'pickup_ring_recruitment_47/bridge_result.json').read_text());ids=json.loads((R/'pickup_ring_recruitment_47/joint_names.json').read_text())['actor_indices'];q=[p['last']['q'][i] for i in ids[7:]];a=ThumbSlidePlanner().plan(p['last'],q);(R/'thumb_slide_preview_47.json').write_text(json.dumps(a,indent=2));print('passed',a['passed']);print(a['rows'][-1])
