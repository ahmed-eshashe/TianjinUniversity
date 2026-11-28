from pathlib import Path
import json,numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent;summary={};fig,axs=plt.subplots(4,1,figsize=(9,10),sharex=True)
for name,label in [('native_level_01','Level wrist; orientation adjustable'),('native_fixed_02','Level wrist; orientation fixed')]:
 n=P/name;r=json.loads((n/'open_result.json').read_text());rows=r['samples'];plan=json.loads((n/'open_live_plan.json').read_text());heights=[];rots=[]
 for x in plan['samples']:
  c=x['candidate'];K=np.array(c['cutting_pose']);heights.append(float((K[:3,:3]@c['hand_root_in_knife_m']+K[:3,3])[2]));rots.append(K[:3,:3]@np.array(c['hand_rotation_in_knife']))
 if not rows:continue
 t=[x['elapsed_s'] for x in rows];axs[0].plot(t,[x['loads_N']['ring'] for x in rows],label=label);axs[1].plot(t,[x['board_support_N'] for x in rows]);axs[2].plot(t,[1000*x['knife_position_error_m'] for x in rows]);axs[3].plot(t,[x['path_fraction']*100 for x in rows])
 summary[name]=dict(passed=r['passed'],reason=r['reason'],windows=len(rows),all_supported=all(x['four_contact_support'] for x in rows),min_ring_N=min(x['loads_N']['ring'] for x in rows),min_board_N=min(x['board_support_N'] for x in rows),max_position_error_mm=1000*max(x['knife_position_error_m'] for x in rows),max_rotation_error_rad=max(x['knife_rotation_error_rad'] for x in rows),final_fraction=rows[-1]['path_fraction'],hold_s=rows[-1]['hold_s'],elapsed_s=rows[-1]['elapsed_s'],planned_height_range_m=max(heights)-min(heights),actual_height_change_range_m=[min(x['wrist_height_change_m'] for x in rows),max(x['wrist_height_change_m'] for x in rows)],max_loads_N={k:max(x['loads_N'][k] for x in rows) for k in rows[0]['loads_N']})
axs[0].set_ylabel('Ring force (N)');axs[0].axhline(.3,c='red',ls='--');axs[0].legend(fontsize=9);axs[1].set_ylabel('Board reaction (N)');axs[1].axhline(.05,c='red',ls='--');axs[1].axhline(.3,c='gray',ls=':');axs[2].set_ylabel('Knife position error (mm)');axs[2].axhline(2,c='red',ls='--');axs[3].set_ylabel('Commanded path (%)');axs[3].set_xlabel('Opening elapsed simulation time (s)')
for ax in axs:ax.grid(alpha=.25)
fig.tight_layout();fig.savefig(P/'support_and_drift.png',dpi=150);(P/'comparison.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
