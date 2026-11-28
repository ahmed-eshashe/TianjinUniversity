from pathlib import Path
import json,sys,numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent;run=P/sys.argv[1];d=json.loads((run/'force_response_result.json').read_text());rows=d['samples'];t=np.array([r['elapsed_s'] for r in rows]);fig,axes=plt.subplots(3,1,figsize=(11,9),sharex=True)
for part in ['thumb','index','middle','ring']:axes[0].plot(t,[r['loads_N'][part] for r in rows],label=part)
axes[0].axhline(.3,color='black',ls='--',lw=1,label='Support threshold');axes[0].set_ylabel('Contact force (N)');axes[0].legend(ncol=5,fontsize=9)
axes[1].plot(t,[r['board_support_N'] for r in rows],color='brown');axes[1].axhline(.65,color='black',ls='--',lw=1,label='Diagnostic board guard');axes[1].set_ylabel('Board support (N)');axes[1].legend(fontsize=9)
axes[2].plot(t,[r['knife_position_error_m']*1000 for r in rows],label='Position error');axes[2].set_ylabel('Fixed-reference drift (mm)');axes[2].set_xlabel('Diagnostic elapsed time (simulated seconds)')
for pulse in d['pulses']:
 if not any(r['control_index']>=60+66*pulse['index'] for r in rows):continue
 start=(60+66*pulse['index'])/20
 for ax in axes:ax.axvspan(start,start+.25,color='gray',alpha=.15)
 axes[2].text(start,axes[2].get_ylim()[1]*.8,pulse['part']+(' −' if pulse['delta_rad']<0 else ' +'),fontsize=8,rotation=90)
for ax in axes:ax.grid(alpha=.25)
fig.suptitle('Stationary finger-command diagnostic — no palm seating or lift');fig.tight_layout();fig.savefig(P/(run.name+'_response.png'),dpi=150);plt.close(fig)
