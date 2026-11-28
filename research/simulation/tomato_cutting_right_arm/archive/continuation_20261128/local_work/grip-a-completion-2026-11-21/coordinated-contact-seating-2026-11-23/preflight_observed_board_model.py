from contact_control import *
from board_manifold_geometry import checked_board_points
from observed_board_force_targets import solve as observed
from ring_loading_force_targets import solve as original
run=P/'native_force_response_17';vectors=[json.loads(x) for x in (run/'force_response_vectors.jsonl').read_text().splitlines()];point_checks=[]
for r in vectors:
 pts=checked_board_points(r,r['board_contacts']);point_checks.append(len(pts))
state=json.loads((run/'force_response_progress.jsonl').read_text().splitlines()[0]);from measured_contact_projection import project
ids=json.loads((run/'joint_names.json').read_text())['actor_indices'];c=project(state,ids)['candidate'];caps=limits[:,1].copy();caps[1]=.315;caps[2:4]=np.minimum(1.45,np.array(c['joint_rad'])[2:4]+.1);desired=[0.,2.1,1.2,1.06,.8,0.];a=original(c,desired,[.6,.6,.6],.75,caps);b=observed(c,desired,[.6,.6,.6],.75,caps);assert a==b
rejections=[]
base=[dict(x) for x in vectors[0]['board_contacts'] if x['force_N']>1e-6]
for name in ['empty','off_surface','separation','normal']:
 contacts=[dict(x) for x in base]
 if name=='empty':contacts=[]
 elif name=='off_surface':contacts[0]['point_m']=(np.array(contacts[0]['point_m'])+[.01,0,.01]).tolist()
 elif name=='separation':contacts[0]['separation_m']=.001
 else:contacts[0]['normal']=[0.,0.,-1.]
 try:checked_board_points(vectors[0],contacts);rejected=False
 except AssertionError:rejected=True
 assert rejected;rejections.append(name)
report=dict(passed=True,recorded_windows_mapped=len(vectors),mapped_contact_counts=sorted(set(point_checks)),original_allocation_unchanged_without_observed_manifold=True,invalid_manifold_cases_rejected=rejections,scope='Offline replay and rejection guards; not native qualification. All force/command bounds unchanged.');(P/'observed_board_model_preflight.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
