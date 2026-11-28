from board_target_scan_model import *
path=json.loads((P/'native_moderate_pressure_entry_11/palm_live_route.json').read_text())['samples'];floor=np.array(json.loads((P/'moderate_pressure_entry_audit.json').read_text())['minimum_finger_forces_N']);rows=[]
for target in [.5,.75,1.,1.25]:
 checks=[]
 for i in [0,4,8,12,16]:
  a=solve(path[i]['candidate'],[0,*floor.tolist(),.6,0],floor,board_min=target);checks.append(dict(index=i,allocation=a));print(target,i,a['feasible'],flush=True)
 rows.append(dict(board_min_N=target,checks=checks,passed=all(x['allocation']['feasible'] for x in checks)))
(P/'board_target_scan.json').write_text(json.dumps(dict(samples=rows,scope='Offline board-support target scan under existing caps; no simulator changes'),indent=2))
