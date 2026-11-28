from pathlib import Path
import json,sys,numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent;run=P/sys.argv[1];rows=[json.loads(x) for x in (run/'wrist_probe_progress.jsonl').read_text().splitlines()];assert rows,'No recorded probe samples';contract=json.loads((run/'wrist_probe_contract_actual.json').read_text());normal=np.array(contract['normal_world']);t=np.array([r['control_index']/20 for r in rows]);baseline=[r for r in rows if 1.5<=r['control_index']/20<3];base=np.mean([r['hand_pose'][:3] for r in baseline or rows[:1]],axis=0);actual=(np.array([r['hand_pose'][:3] for r in rows])-base)@normal*1e6;fig,axes=plt.subplots(3,1,figsize=(10,8),sharex=True)
axes[0].plot(t,np.array([r['probe_distance_m'] for r in rows])*1e6,label='Commanded wrist displacement');axes[0].plot(t,actual,label='Measured hand displacement from diagnostic baseline');axes[0].set_ylabel('Outward displacement (µm)');axes[0].legend(fontsize=8)
for part in ['ring']:axes[1].plot(t,[r['loads_N'][part] for r in rows],label='Ring contact force')
axes[1].plot(t,[r['board_support_N'] for r in rows],label='Board support');axes[1].set_ylabel('Force (N)');axes[1].legend(fontsize=8)
for part in ['thumb','index','middle']:axes[2].plot(t,[r['loads_N'][part] for r in rows],label=part.capitalize())
axes[2].axhline(.3,color='red',ls='--',lw=1,label='Original finger support threshold');axes[2].set_ylabel('Force (N)');axes[2].set_xlabel('Diagnostic time (s)');axes[2].legend(fontsize=8,ncol=4)
for ax in axes:
 ax.grid(alpha=.25)
 for boundary in [3,5,8,10]:ax.axvline(boundary,color='gray',alpha=.4,ls=':',lw=1)
is_control=contract.get('diagnostic_mode')=='fixed_wrist_control';fig.suptitle('Fixed-wrist control — measured settling' if is_control else 'Fixed-finger wrist release and return — measured diagnostic',fontsize=14);fig.text(.5,.015,'No palm-grip or lift qualification. Vertical guides mark the matched trial timing; no wrist pulse.' if is_control else 'No palm-grip or lift qualification. Vertical guides: release starts, hold starts, return starts, recovery starts.',ha='center',fontsize=9);fig.tight_layout(rect=(0,.035,1,.96));out=P/(run.name+'_wrist_response.png');fig.savefig(out,dpi=150);print(out)
