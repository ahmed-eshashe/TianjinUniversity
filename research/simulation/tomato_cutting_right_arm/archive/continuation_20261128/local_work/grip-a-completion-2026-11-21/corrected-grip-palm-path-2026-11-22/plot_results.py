from pathlib import Path
import json,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent;fig,ax=plt.subplots(1,2,figsize=(11,4.2))
for name,label in [('native_palm_01','Initial entry'),('native_palm_03','Settled, slower entry')]:
 rows=json.loads((P/name/'palm_result.json').read_text())['samples'];t=[x['elapsed_s'] for x in rows];ax[0].plot(t,[x['loads_N']['ring'] for x in rows],label=label);ax[1].plot(t,[x['path_s'] for x in rows],label=label)
ax[0].axhline(.3,color='#333',linestyle='--',label='Support threshold');ax[0].set_ylabel('Measured ring load (N)');ax[0].set_title('Both entries stop on loss of ring support');ax[1].set_ylabel('Progress along nominal path (s)');ax[1].set_title('Slowing advances farther, but remains unqualified')
for a in ax:a.set_xlabel('Simulation time in entry trial (s)');a.spines[['top','right']].set_visible(False);a.legend(fontsize=8)
fig.suptitle('Actual Isaac Sim entry tests — no palm seating achieved');fig.tight_layout();fig.savefig(P/'native_entry_validation.png',dpi=160)
