from contact_control import *
import sys
n=P/sys.argv[1];initial=json.loads((n/'palm_measured_start.json').read_text());rows=[json.loads(x) for x in (n/'palm_progress.jsonl').read_text().splitlines()];last=rows[-1];ids=json.loads((n/'joint_names.json').read_text())['actor_indices'][7:]
def gap(s):
 rel=np.linalg.inv(matrix(s['knife_pose']))@matrix(s['hand_pose']);return m.audit(rel[:3,:3],rel[:3,3],np.array(s['q'])[ids])['right_rh_hand_base_link']['handle']['distance_m']
a,b=gap(initial),gap(last);print(json.dumps(dict(elapsed_s=last['elapsed_s'],state=last['state'],actual_inward_mm=1000*(a-b),actual_gap_mm=1000*b,path_fraction=last['path_fraction']),indent=2))
