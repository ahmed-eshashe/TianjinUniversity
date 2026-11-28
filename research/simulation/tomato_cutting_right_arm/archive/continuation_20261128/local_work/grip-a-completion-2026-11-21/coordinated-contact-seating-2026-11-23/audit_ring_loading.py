from ring_loading_force_targets import *
from clearance_cache import ClearanceCache
n=P/'native_adaptive_board_entry_13';rows=[json.loads(x) for x in (n/'palm_progress.jsonl').read_text().splitlines()];projections=[json.loads(x) for x in (n/'measured_contact_checks.jsonl').read_text().splitlines()];path=json.loads((n/'palm_live_route.json').read_text())['samples'];hqpath=np.array([x['candidate']['joint_rad'] for x in path]);times=np.arange(len(path))*.5;checks=[];checker=ClearanceCache()
anchors=[(x['candidate'],rows[0],'planned') for x in path]
for anchor in projections[::max(1,len(projections)//10)]:
 r=min(rows,key=lambda x:abs(x['sim_s']-anchor['sim_s']));anchors.append((anchor['projection']['candidate'],r,'measured'))
for index,(c,r,kind) in enumerate(anchors):
 hq=np.array(c['joint_rad']) if kind=='planned' else np.array([np.interp(r['path_s'],times,hqpath[:,j]) for j in range(6)]);caps=limits[:,1].copy();caps[1]=.315;caps[2:4]=np.minimum(1.45,hq[2:4]+.1)
 a=solve(c,[0,*r['minimum_finger_forces_N'],.8,0],r['minimum_finger_forces_N'],board_min=.75,command_caps=caps);l=checker.check(c,np.array(c['joint_rad'])+a['preload_rad']) if a['feasible'] else None;row=dict(index=index,kind=kind,allocation=a,loaded=l,passed=bool(a['feasible'] and l and l['passed']));checks.append(row);print(index,kind,row['passed'],flush=True)
(P/'ring_loading_audit.json').write_text(json.dumps(dict(samples=checks,passed=all(r['passed'] for r in checks),scope='Offline candidate ring target 0.75–0.85N, original 4N safety cap and -0.028rad preload bound unchanged. Not enabled in native controller.'),indent=2))
