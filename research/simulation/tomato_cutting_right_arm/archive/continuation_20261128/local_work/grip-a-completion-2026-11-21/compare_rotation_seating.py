"""Compare completed diagnostic runs, retaining their failure outcomes."""
from pathlib import Path
import json,math
R=Path(__file__).resolve().parent
names=['cage_balanced_closure_21','contact_directed_seating_22b','palm_advance_seating_23','thumb_yielding_seating_24','gravity_assisted_seating_26','full_pose_axial_seating_28','full_pose_axial_seating_28_repeat']
rows=[]
for name in names:
 f=R/name/'result.json'
 if not f.exists():continue
 x=json.loads(f.read_text());g=R/(name+'_geometry_diagnostics.json');geometry=json.loads(g.read_text())['rows'] if g.exists() else []
 gaps=[s.get('planner',{}).get('palm_gap_m') for s in x['samples']];gaps=[v for v in gaps if v is not None]
 if geometry:gaps=[v['palm_gap_m'] for v in geometry]
 t4=next((s for s in x['samples'] if s['sim_s']>=4),None);t7=next((s for s in x['samples'] if s['sim_s']>=7),None)
 rows.append(dict(name=name,passed=x['passed'],reason=x['reason'],sim_s=x['sim_s'],max_rotation_deg=math.degrees(x['max_acquisition_rotation_rad']),rotation_at_7s_deg=math.degrees(t7['acquisition_rotation_rad']) if t7 else None,max_contact_load_N=x['max_contact_load_N'],final_palm_gap_mm=1000*gaps[-1] if gaps else None,final_loads=x['mean_loads'],final_hold_s=x['metrics'].get('hold_s',0),result=str(f)))
out=dict(scope='Initialized medium-knife cage seating tests, not pickup or learned behavior.',interrupted_test='contact_directed_seating_22 has no final result after disk exhaustion; excluded from validation.',baseline_physics_unchanged=True,training=False,demonstration_collection=False,rows=rows);(R/'ROTATION_SEATING_COMPARISON.json').write_text(json.dumps(out,indent=2));print(json.dumps(rows,indent=2))
