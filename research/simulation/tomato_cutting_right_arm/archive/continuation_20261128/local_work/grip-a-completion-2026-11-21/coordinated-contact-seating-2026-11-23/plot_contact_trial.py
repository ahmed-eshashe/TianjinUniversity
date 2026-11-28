from pathlib import Path
import json,sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent;name=sys.argv[1];data=json.loads((P/name/'palm_result.json').read_text());rows=data['samples'];t=[r['elapsed_s'] for r in rows]
fig,axes=plt.subplots(3,1,figsize=(10,8),sharex=True,constrained_layout=True)
for part,color in [('thumb','#b45d18'),('index','#2676b8'),('middle','#338b4a'),('ring','#9b3689'),('palm','#333333')]:axes[0].plot(t,[r['loads_N'][part] for r in rows],label=part,color=color)
axes[0].axhline(.3,color='red',ls='--',lw=1,label='support threshold');axes[0].set_ylabel('Measured force (N)');axes[0].legend(ncol=3,fontsize=8)
axes[1].plot(t,[r['ring_applied_command_rad'] for r in rows],label='ring command');axes[1].set_ylabel('Ring command (rad)');axes[1].legend()
axes[2].plot(t,[r['path_fraction']*100 for r in rows],label='Commanded entry progress');axes[2].set_ylabel('Entry path (%)');axes[2].set_xlabel('Time since handover test began (s)')
for ax in axes:ax.grid(alpha=.2)
last=None
for r in rows:
 if r['state']!=last:
  axes[0].axvline(r['elapsed_s'],color='gray',ls=':',lw=1);axes[0].text(r['elapsed_s'],1.01,r['state'].replace('_',' '),transform=axes[0].get_xaxis_transform(),fontsize=8,rotation=25);last=r['state']
fig.suptitle(name+'\n'+('Entry protocol passed; firm grip still unqualified' if data['passed'] else 'Stopped: '+str(data['reason'])),fontsize=11)
fig.savefig(P/(name+'_contact_trace.png'),dpi=150)
