from pathlib import Path
import json,numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent
runs=[('native_observed_board_entry_19','19: no upper wrist pause'),('native_force_window_wrist_entry_20','20: pause above 0.85 N'),('native_motion_force_window_entry_21','21: motion pause above 1.2 N')]
fig,axes=plt.subplots(3,1,figsize=(10,9),sharex=True)
for name,label in runs:
 rows=[json.loads(x) for x in (P/name/'palm_progress.jsonl').read_text().splitlines()];t=[r['elapsed_s'] for r in rows]
 axes[0].plot(t,[r['loads_N']['ring'] for r in rows],label=label)
 axes[1].plot(t,[r['board_support_N'] for r in rows])
 axes[2].plot(t,[100*r['path_fraction'] for r in rows])
axes[0].axhline(4,color='red',ls='--',lw=1,label='Unchanged ring safety cap')
axes[0].axhspan(.75,.85,color='green',alpha=.12,label='Ring control target band');axes[0].set_ylabel('Ring contact force (N)');axes[0].legend(fontsize=8,loc='upper left',ncol=2)
axes[1].axhline(.65,color='black',ls='--',lw=1,label='Unchanged progression gate');axes[1].set_ylabel('Board support (N)');axes[1].legend(fontsize=8)
axes[2].set_ylabel('Planned path progression (%)');axes[2].set_xlabel('Time since seating trial began (s)')
for ax in axes:ax.grid(alpha=.25)
fig.suptitle('Wrist pauses limited force, but did not achieve palm seating',fontsize=14)
fig.text(.5,.015,'All three trials stalled; planned progression is not measured inward movement. No firm grip or lift qualified.',ha='center',fontsize=9)
fig.tight_layout(rect=(0,.035,1,.96));fig.savefig(P/'wrist_pause_comparison.png',dpi=150);print(P/'wrist_pause_comparison.png')
