from recruitment_screen import *
from grasp_reference_v1 import GRASP_LOCAL
rows=[json.loads(x) for x in (P/'checkpoint_subset_entry_05/subset_entry_progress.jsonl').read_text().splitlines()];out=[]
for i in np.linspace(0,len(rows)-1,8,dtype=int):
 r=rows[i];E=np.array(r['expected_knife_world']);A=mat(r['knife_pose']);local=np.array(GRASP_LOCAL);ge=(E[:3,:3]@local+E[:3,3])-(A[:3,:3]@local+A[:3,3]);re=E[:3,3]-A[:3,3];out.append(dict(elapsed_s=r['elapsed_s'],root_error_mm=float(np.linalg.norm(re)*1000),grasp_error_mm=float(np.linalg.norm(ge)*1000),root_error_vector_mm=(re*1000).tolist(),grasp_error_vector_mm=(ge*1000).tolist(),accepted_fraction=r['feedback_correction']['accepted_fraction']))
(P/'subset_grasp_error_v1_audit.json').write_text(json.dumps(out,indent=2));print(json.dumps(out[-3:],indent=2))
