from pathlib import Path
import json,math
W=Path(__file__).resolve().parent;old=W.parent/'vision_knife_pickup_generalization_20261114_v33'
def summarize(p):
 t=json.loads((p/'trajectory.json').read_text());result=json.loads((p/'result.json').read_text()) if (p/'result.json').exists() else {};start=[x for x in t if x['phase']=='settle'][-1];phases={}
 for label in dict.fromkeys(x['phase'] for x in t):
  xs=[x for x in t if x['phase']==label];phases[label]=dict(samples=len(xs),start_sim_s=xs[0]['sim_s'],end_sim_s=xs[-1]['sim_s'],opposed_samples=sum(x['opposed'] for x in xs),maximum_sampled_contact_force_N=max(x['force_max_N'] for x in xs),maximum_sampled_finger_normal_force_N=max([max(x['loads'].values()) for x in xs]),maximum_sampled_compression_m=max(x.get('max_compliant_compression_m',0.) for x in xs),maximum_sampled_handle_rise_m=max(x['handle_height_m']-start['handle_height_m'] for x in xs),maximum_sampled_hold_s=max(x['hold_s'] for x in xs))
 return dict(directory=str(p),success=result.get('success',False),failure=(p/'failure.txt').read_text().splitlines()[-1] if (p/'failure.txt').exists() else None,wall_s=result.get('wall_s'),phases=phases,final_phase=t[-1]['phase'],final_handle_displacement_m=math.dist(t[-1]['knife_pose'][:3],start['knife_pose'][:3]),maximum_contact_force_N=result.get('maximum_contact_load_N'),compression_stop=json.loads((p/'compression_stop.json').read_text()) if (p/'compression_stop.json').exists() else None)
rows={'rigid':summarize(old/'datasets/v46_preserve_established_grip_teacher/train_medium_face180_00'),'compliant':summarize(W/'datasets/difficult_teacher01/train_medium_face180_00')}
(W/'reports/native_comparison.json').write_text(json.dumps(rows,indent=2));print(json.dumps(rows,indent=2))
