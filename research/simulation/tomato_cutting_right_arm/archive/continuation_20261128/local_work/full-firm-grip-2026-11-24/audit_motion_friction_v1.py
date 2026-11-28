from recruitment_screen import *
from motion_force_check_v1 import check
from subset_entry_force_check_v2 import check as static_check
plan=json.loads((P/'subset_entry_v2_preflight.json').read_text());nodes=plan['samples'];required=('thumb','index','middle','pinky');rows=[];regression=[]
for i in [0,1,10,20,30,40]:
 c=nodes[i]['candidate'];a=check(c,required_parts=required);b=static_check(c,required_parts=required);regression.append(all(x['feasible']==y['feasible'] and (not x['feasible'] or np.max(abs(np.array(x['loads_N'])-y['loads_N']))<1e-10) for x,y in zip(a,b)))
assert all(regression)
for i,(a,b) in enumerate(zip(nodes,nodes[1:])):
 c=dict(a['candidate'],motion_next=b['candidate']);f=check(c,required_parts=required)[0];rows.append(dict(index=i,u=a['u'],feasible=f['feasible'],force=f));print('MOTION_FRICTION',i,f['feasible'],flush=True)
report=dict(static_regression_passed=all(regression),feasible_count=sum(x['feasible'] for x in rows),samples=rows,scope='Offline hypothesis: restrict contact friction to two cone rays nearest the planned relative sliding direction. Conservatively uses existing planning cones; not a native friction law identification or proof. No physics/controller changes.');(P/'motion_friction_v1_audit.json').write_text(json.dumps(report,indent=2))
