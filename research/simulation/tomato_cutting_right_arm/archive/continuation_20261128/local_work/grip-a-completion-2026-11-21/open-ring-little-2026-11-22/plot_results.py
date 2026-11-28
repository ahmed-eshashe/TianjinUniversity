from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent
fig,axs=plt.subplots(3,1,figsize=(9,8),sharex=True)
for name,label in [('native_open_01','68 / 80 degree target'),('native_open_02','69 / 85 degree target')]:
 f=P/name/'open_result.json'
 if not f.exists():continue
 rows=json.loads(f.read_text())['samples']
 if not rows:continue
 t=[s['elapsed_s'] for s in rows]
 axs[0].plot(t,[s['loads_N']['ring'] for s in rows],label=label)
 axs[1].plot(t,[s['board_support_N'] for s in rows])
 axs[2].plot(t,[s['path_fraction']*100 for s in rows])
axs[0].axhline(.3,c='red',ls='--');axs[0].set_ylabel('Ring force (N)');axs[0].legend()
axs[1].axhline(.05,c='red',ls='--');axs[1].set_ylabel('Board support (N)')
axs[2].set_ylabel('Commanded path (%)');axs[2].set_xlabel('Opening elapsed simulation time (s)')
for ax in axs:ax.grid(alpha=.25)
fig.suptitle('More open ring / little finger - native support checks');fig.tight_layout();fig.savefig(P/'support_checks.png',dpi=150)
