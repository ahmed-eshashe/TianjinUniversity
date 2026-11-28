from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent
runs=['native_feedback_01','native_contact_only_02']
summary={}
fig,axs=plt.subplots(2,2,figsize=(11,7),constrained_layout=True)
for run in runs:
 r=json.loads((P/run/'open_result.json').read_text());v=json.loads((P/('VALIDATION_'+run+'.json')).read_text());s=r['samples'];checks=[json.loads(x) for x in (P/run/'feedback_checks.jsonl').read_text().splitlines()]
 a=dict(passed=r['passed'],reason=r['reason'],elapsed_s=s[-1]['elapsed_s'],path_fraction=s[-1]['path_fraction'],samples=len(s),supported_windows=sum(x['four_contact_support'] for x in s),feedback_checks=len(checks),feedback_checks_passed=sum(x['passed'] for x in checks),max_position_error_mm=1000*max(x['knife_position_error_m'] for x in s),max_rotation_error_rad=max(x['knife_rotation_error_rad'] for x in s),minimum_board_N=min(x['board_support_N'] for x in s),minimum_loads_N={k:min(x['loads_N'][k] for x in s) for k in s[0]['loads_N']},final_hold_s=s[-1]['hold_s'],max_correction_mm=1000*max(np.linalg.norm(x['correction_m']) for x in s))
 for k in ['ring_opened_deg','little_opened_deg','actual_inward_m','final_palm_gap_m','palm_contact_load_N','posture_qualified','preservation_manifest_entries','preservation_mismatches','original_actor_functions_unchanged','runtime_physics_matches','launch_argument_changes']:a[k]=v[k]
 summary[run]=a
 t=[x['elapsed_s'] for x in s];label='Wrist correction + contact refit' if run==runs[0] else 'Contact refit only'
 axs[0,0].plot(t,[1000*x['knife_position_error_m'] for x in s],label=label)
 axs[0,1].plot(t,[x['loads_N']['ring'] for x in s],label=label)
 axs[1,0].plot(t,[100*x['path_fraction'] for x in s],label=label)
 axs[1,1].plot(t,[x['board_support_N'] for x in s],label=label)
axs[0,0].axhline(1,color='grey',ls=':',label='Advance pause (1 mm)');axs[0,0].axhline(2,color='red',ls='--',label='Existing stop (2 mm)')
axs[0,1].axhline(.3,color='red',ls='--');axs[1,1].axhline(.05,color='red',ls='--')
for ax,title,ylabel in zip(axs.flat,['Knife displacement','Ring support','Opening path advancement','Board support'],['mm','N','%','N']):
 ax.set(title=title,xlabel='Opening-phase simulation time (s)',ylabel=ylabel);ax.grid(alpha=.2)
axs[0,0].legend(fontsize=7);fig.suptitle('Isolated drift-control tests — no training; baseline and physics unchanged')
fig.savefig(P/'support_and_drift.png',dpi=150);plt.close(fig)
(P/'comparison.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary,indent=2))
