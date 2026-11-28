from contact_control import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
runs=[('native_motion_force_window_entry_21','Trial 21: previous force targets'),('native_opposition_entry_22','Trial 22: more thumb/index support')];fig,axes=plt.subplots(3,1,figsize=(10,9),sharex=True);saved=[]
for name,label in runs:
 run=P/name;rows=[json.loads(x) for x in (run/'palm_progress.jsonl').read_text().splitlines()];initial=json.loads((run/'palm_measured_start.json').read_text());ids=json.loads((run/'joint_names.json').read_text())['actor_indices'][7:]
 def gap(s):
  rel=np.linalg.inv(matrix(s['knife_pose']))@matrix(s['hand_pose']);vs=m.world(rel[:3,:3],rel[:3,3],np.array(s['q'])[ids])['right_rh_hand_base_link'];return min(convex_distance(v,h)['distance_m'] for v in vs for h in m.handle)
 initial_gap=gap(initial);sampled=[rows[i] for i in sorted(set(range(0,len(rows),5))|{len(rows)-1})];curve=[dict(elapsed_s=r['elapsed_s'],actual_inward_mm=1000*(initial_gap-gap(r))) for r in sampled];saved.append(dict(run=name,initial_gap_m=initial_gap,samples=curve));axes[0].plot([r['elapsed_s'] for r in curve],[r['actual_inward_mm'] for r in curve],label=label);t=[r['elapsed_s'] for r in rows];axes[1].plot(t,[r['loads_N']['ring'] for r in rows]);axes[2].plot(t,[r['board_support_N'] for r in rows]);print(name,curve[-1],flush=True)
axes[0].axhline(0,color='gray',lw=1);axes[0].set_ylabel('Measured inward movement (mm)');axes[0].legend(fontsize=9);axes[1].axhspan(.75,.85,color='green',alpha=.12);axes[1].set_ylabel('Ring force (N)');axes[2].axhline(.65,color='black',ls='--',lw=1,label='Unchanged board progression gate');axes[2].set_ylabel('Board support (N)');axes[2].set_xlabel('Time since seating trial began (s)');axes[2].legend(fontsize=9)
for ax in axes:ax.grid(alpha=.25)
fig.suptitle('More thumb/index support improved entry, but both trials stalled',fontsize=14);fig.text(.5,.015,'All recorded windows supported. Palm force remained zero. Neither trial qualified a grip or lift.',ha='center',fontsize=9);fig.tight_layout(rect=(0,.035,1,.96));fig.savefig(P/'actual_seating_progress_21_22.png',dpi=150);(P/'actual_seating_progress_21_22.json').write_text(json.dumps(saved,indent=2))
