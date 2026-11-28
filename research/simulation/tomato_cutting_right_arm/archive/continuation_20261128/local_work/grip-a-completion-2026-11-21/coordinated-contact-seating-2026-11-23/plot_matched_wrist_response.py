from pathlib import Path
import json,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
p=Path(__file__).resolve().parent
fig,axes=plt.subplots(3,1,figsize=(10,9),sharex=True)
for name,label,color in [('native_wrist_release_probe_24','10 µm wrist pulse','#225ea8'),('native_fixed_wrist_control_25','Wrist held fixed','#e6550d')]:
 rows=[json.loads(x) for x in (p/name/'wrist_probe_progress.jsonl').read_text().splitlines()];t=np.array([r['control_index']/20 for r in rows]);axes[0].plot(t,[r['loads_N']['ring'] for r in rows],label=label,color=color);axes[1].plot(t,[r['knife_rotation_error_rad'] for r in rows],color=color);axes[2].plot(t,[r['board_support_N'] for r in rows],color=color)
axes[0].set_ylabel('Ring contact force (N)');axes[1].set_ylabel('Knife rotation error (rad)');axes[2].set_ylabel('Board support (N)');axes[2].set_xlabel('Diagnostic time (s)');axes[0].legend();axes[0].axhline(1.2,ls=':',color='gray',label='Motion pause threshold');axes[1].axhline(.005,ls='--',color='crimson',label='Original progression gate');axes[1].legend();axes[2].axhline(.65,ls='--',color='crimson',label='Original board gate');axes[2].legend()
for ax in axes:
 ax.axvline(3,ls=':',color='gray');ax.grid(alpha=.2)
fig.suptitle('Matched trials: extra ring unloading from a small wrist pulse');fig.text(.5,.015,'Both trials retained four-finger support. Neither established palm contact or a qualified grip.',ha='center');fig.tight_layout(rect=[0,.04,1,.96]);fig.savefig(p/'matched_wrist_response_24_25.png',dpi=160)
