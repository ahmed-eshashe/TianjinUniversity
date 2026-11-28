from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent
fig,axes=plt.subplots(3,1,figsize=(9,8),sharex=True)
summary={}
for run,label in [('native_handover_02','02: wrist following; offset not held between updates'),('native_handover_03','03: planned wrist + fitted ring; offset held')]:
 n=P/run
 if not (n/'palm_result.json').exists():continue
 r=json.loads((n/'palm_result.json').read_text());rows=r['samples']
 if not rows:continue
 t=[x['elapsed_s'] for x in rows]
 axes[0].plot(t,[x['loads_N']['ring'] for x in rows],label=label)
 axes[1].plot(t,[x['knife_rotation_error_rad'] for x in rows])
 axes[2].plot(t,[x['path_fraction']*100 for x in rows])
 summary[run]=dict(passed=r['passed'],reason=r['reason'],samples=len(rows),four_support_all_windows=all(x['four_contact_support'] for x in rows),min_ring_N=min(x['loads_N']['ring'] for x in rows),max_rotation_error_rad=max(x['knife_rotation_error_rad'] for x in rows),last_elapsed_s=t[-1],last_path_percent=rows[-1]['path_fraction']*100)
axes[0].axhline(.3,color='red',ls='--',label='Support threshold');axes[0].set_ylabel('Ring load (N)');axes[0].legend(fontsize=8)
axes[1].axhline(.02,color='red',ls='--');axes[1].set_ylabel('Knife rotation error (rad)')
axes[2].set_ylabel('Commanded pilot path (%)');axes[2].set_xlabel('Entry elapsed simulation time (s)')
for ax in axes:ax.grid(alpha=.25)
fig.suptitle('Isolated ring-support trials — no training or lift');fig.tight_layout();fig.savefig(P/'ring_support_comparison.png',dpi=160);plt.close(fig)
(P/'comparison.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
