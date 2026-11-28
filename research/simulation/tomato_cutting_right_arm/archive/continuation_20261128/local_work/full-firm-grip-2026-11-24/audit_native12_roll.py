from recruitment_screen import *
import importlib
name=sys.argv[1];mod=importlib.import_module(name);s=json.loads((P/'native_recruitment_12/recruitment_result.json').read_text());assert s['passed'];state=s['last'];board_contacts=s['samples'][-1]['board_contacts'];r=mod.plan(state,ids,dict(knife_pose=state['knife_pose'],contacts=board_contacts));(P/(name+'_native12.json')).write_text(json.dumps(r,indent=2));print('RESULT',r['passed'])
