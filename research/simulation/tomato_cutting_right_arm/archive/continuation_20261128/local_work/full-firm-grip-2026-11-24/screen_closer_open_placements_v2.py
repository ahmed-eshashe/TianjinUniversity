from pathlib import Path
import json,traceback
from plan_closer_open_placement_screen_v2 import plan,ids
P=Path(__file__).resolve().parent
state=json.loads((P/'native_recruitment_13/open_reach_result.json').read_text())['last']
rows=[]
for beta in [.04,.06,.08,.10,.15,.20]:
 try:
  r=plan(state,ids,beta);row=dict(beta=beta,passed=r['passed'],result=r)
 except Exception as e:row=dict(beta=beta,passed=False,error=repr(e),traceback=traceback.format_exc())
 rows.append(row);print('PLACEMENT_SCREEN',beta,row['passed'],row.get('error'),flush=True)
 (P/'closer_open_placements_v2_screen.json').write_text(json.dumps(dict(samples=rows,scope='Offline geometry only; no native qualification or baseline edits'),indent=2))
