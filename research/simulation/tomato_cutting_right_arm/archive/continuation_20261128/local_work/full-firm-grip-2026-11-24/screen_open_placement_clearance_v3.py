from pathlib import Path
import json,traceback
from plan_open_placement_clearance_v3 import plan,ids,m,mat
P=Path(__file__).resolve().parent
state=json.loads((P/'native_recruitment_13/open_reach_result.json').read_text())['last']
rows=[]
for beta,height in [(b,h) for b in [.06,.10,.15,.20,.30,.40] for h in [.013,.016,.020]]:
 try:
  r=plan(state,ids,beta,height);row=dict(beta=beta,raise_m=height,passed=r['passed'],result=r)
 except Exception as e:row=dict(beta=beta,raise_m=height,passed=False,error=repr(e),traceback=traceback.format_exc())
 rows.append(row);print('CLEARANCE_SCREEN',beta,height,row['passed'],row.get('error'),flush=True)
 (P/'open_placement_clearance_v3_screen.json').write_text(json.dumps(dict(samples=rows,scope='Offline geometry only, same collision criteria; native grip/force validation required'),indent=2))
