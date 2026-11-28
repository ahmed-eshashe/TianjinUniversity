from pathlib import Path
import json,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent
fig,axes=plt.subplots(1,2,figsize=(11,4),sharey=True)
for ax,name in zip(axes,['native_bridge_01','native_bridge_02']):
 f=P/name/'native_bridge_result.json'
 if not f.exists():continue
 d=json.loads(f.read_text());rows=d['samples']
 for part in ['thumb','index','middle','ring']:
  ax.plot([x['elapsed_s'] for x in rows],[x['loads_N'][part] for x in rows],label=part)
 ax.axhline(.3,color='#333',linestyle='--',lw=1,label='Support threshold');ax.set_title(name+' — '+('passed' if d['passed'] else 'not validated'));ax.set_xlabel('Time in connection probe (s)');ax.spines[['top','right']].set_visible(False)
axes[0].set_ylabel('Control-window contact load (N)');axes[1].legend(fontsize=8);fig.suptitle('Actual Isaac Sim connection tests');fig.tight_layout();fig.savefig(P/'native_support_validation.png',dpi=160)
