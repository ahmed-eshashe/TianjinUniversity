from pathlib import Path
import json,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent;d=json.loads((P/'orientation_prebridge_01/orientation_result.json').read_text());r=d['samples'];t=[x['elapsed_s'] for x in r];fig,axes=plt.subplots(1,2,figsize=(11,4.2))
axes[0].plot(t,np.rad2deg([x['knife_rotation_error_rad'] for x in r]),color='#26778c',label='Measured knife error');axes[0].axhline(np.rad2deg(.02),linestyle='--',color='#ad442c',label='Unchanged 1.146° tolerance');axes[0].set_ylabel('Orientation error (degrees)');axes[0].set_title('Knife-pose feedback: two bounded corrections')
for part in ['thumb','index','middle','ring']:axes[1].plot(t,[x['loads_N'][part] for x in r],label=part)
axes[1].axhline(.3,linestyle='--',color='#333',label='Support threshold');axes[1].set_ylabel('Control-window contact force (N)');axes[1].set_title('One 0.05 s ring-force dip; final hold passes')
for a in axes:a.axvspan(t[-1]-3,t[-1],color='#87bc81',alpha=.18);a.set_xlabel('Simulation time during correction (s)');a.legend(fontsize=8);a.spines[['top','right']].set_visible(False)
fig.suptitle('Actual Isaac Sim orientation correction — not palm seating');fig.tight_layout();fig.savefig(P/'orientation_validation.png',dpi=160)
