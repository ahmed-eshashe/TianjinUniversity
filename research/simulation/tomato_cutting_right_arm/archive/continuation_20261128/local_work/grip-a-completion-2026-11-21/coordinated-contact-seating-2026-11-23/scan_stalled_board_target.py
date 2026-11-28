from board_target_scan_model import *
from clearance_cache import ClearanceCache
n=P/'native_board_gap_entry_12';r=json.loads((n/'palm_progress.jsonl').read_text().splitlines()[-1]);projection=json.loads((n/'measured_contact_checks.jsonl').read_text().splitlines()[-1])['projection'];floor=r['minimum_finger_forces_N'];rows=[];checker=ClearanceCache()
for minimum in [.75,.8,.85,.9,.95,1.]:
 a=solve(projection['candidate'],r['pressure_target_N'],floor,board_min=minimum);l=checker.check(projection['candidate'],np.array(projection['candidate']['joint_rad'])+a['preload_rad']) if a['feasible'] else None;row=dict(board_min_N=minimum,allocation=a,loaded=l,passed=bool(a['feasible'] and l and l['passed']));rows.append(row);print(minimum,row['passed'],a.get('part_normal_N'),flush=True)
(P/'stalled_board_target_scan.json').write_text(json.dumps(dict(samples=rows,source_elapsed_s=r['elapsed_s'],measured_board_N=r['board_support_N'],scope='Offline feasible board-target increase at recorded stalled pose; no native change'),indent=2))
