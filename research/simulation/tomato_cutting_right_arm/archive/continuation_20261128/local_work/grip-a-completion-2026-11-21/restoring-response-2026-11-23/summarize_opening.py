from pathlib import Path
import json,numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent
fig,axs=plt.subplots(2,2,figsize=(11,7),constrained_layout=True);results={}
for name in ['native_restoring_03','native_restoring_repeat_04']:
 if not (P/name/'open_result.json').exists():continue
 r=json.loads((P/name/'open_result.json').read_text());v=json.loads((P/('VALIDATION_'+name+'.json')).read_text());rows=r['samples'];checks=[json.loads(x) for x in (P/name/'feedback_checks.jsonl').read_text().splitlines()];response=json.loads((P/name/'response_acceptance.json').read_text())
 d=dict(passed=r['passed'],reason=r['reason'],response_acceptance=response,samples=len(rows),supported_windows=sum(x['four_contact_support'] for x in rows),elapsed_s=rows[-1]['elapsed_s'],path_fraction=rows[-1]['path_fraction'],max_position_mm=1000*max(x['knife_position_error_m'] for x in rows),max_rotation_rad=max(x['knife_rotation_error_rad'] for x in rows),min_ring_N=min(x['loads_N']['ring'] for x in rows),min_board_N=min(x['board_support_N'] for x in rows),online_checks=len(checks),passed_online_checks=sum(x['passed'] for x in checks),max_correction_mm=1000*max(np.linalg.norm(x['correction_m']) for x in rows))
 for k in ['ring_opened_deg','little_opened_deg','final_palm_gap_m','actual_inward_m','palm_contact_load_N','posture_qualified','preservation_manifest_entries','preservation_mismatches','runtime_physics_matches','original_actor_functions_unchanged']:d[k]=v[k]
 results[name]=d;t=[x['elapsed_s'] for x in rows];label='First combined test' if name.endswith('03') else 'Fresh-acquisition repeat'
 for ax,values in zip(axs.flat,[[1000*x['knife_position_error_m'] for x in rows],[x['loads_N']['ring'] for x in rows],[100*x['path_fraction'] for x in rows],[1000*x['correction_m'][0] for x in rows]]):ax.plot(t,values,label=label,linestyle="--" if name.endswith("04") else "-")
axs[0,0].axhline(1,color='grey',ls=':',label='Advance gate');axs[0,0].axhline(2,color='red',ls='--',label='Original stop');axs[0,1].axhline(.3,color='red',ls='--')
for ax,title,ylabel in zip(axs.flat,['Knife displacement','Ring support','Opening path advancement','Positive-X wrist correction'],['mm','N','%','mm']):ax.set(title=title,xlabel='Opening simulation time (s)',ylabel=ylabel);ax.grid(alpha=.2)
axs[0,0].legend(fontsize=7);fig.suptitle('Measured restoring response applied during opening — no training');fig.savefig(P/'opening_repeat_comparison.png',dpi=150);plt.close(fig);(P/'opening_comparison.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(results,indent=2))
