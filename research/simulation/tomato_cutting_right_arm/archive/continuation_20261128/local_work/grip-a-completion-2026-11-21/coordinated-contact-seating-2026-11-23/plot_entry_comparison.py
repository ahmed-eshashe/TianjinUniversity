from contact_control import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
name='right_rh_hand_base_link'
def fast_gap(state):
 rel=np.linalg.inv(matrix(state['knife_pose']))@matrix(state['hand_pose']);r,t=rel[:3,:3],rel[:3,3]
 return min(convex_distance(v@r.T+t,h)['distance_m'] for v in m.shapes[name] for h in m.handle)
fig,axes=plt.subplots(3,1,figsize=(10,9),sharex=True);summary=[]
for run,label in [('native_adaptive_board_entry_13','13: adaptive force'),('native_recovery_entry_14','14: bounded recovery'),('native_ring_loading_entry_15','15: higher ring target'),('native_balanced_ring_entry_16','16: lighter targets (support loss)')]:
 n=P/run;initial=json.loads((n/'palm_measured_start.json').read_text());rows=[json.loads(x) for x in (n/'palm_progress.jsonl').read_text().splitlines()];ids=json.loads((n/'joint_names.json').read_text())['actor_indices'][7:];g0=fast_gap(initial)
 for row in [initial,rows[len(rows)//2],rows[-1]]:
  q=np.array(row['q'])[ids];assert np.allclose(m.hand.transforms(q)[name],np.eye(4));rel=np.linalg.inv(matrix(row['knife_pose']))@matrix(row['hand_pose']);exact=m.audit(rel[:3,:3],rel[:3,3],q)[name]['handle']['distance_m'];assert abs(fast_gap(row)-exact)<1e-9
 selected=rows[::5]+[rows[-1]];times=[r['elapsed_s'] for r in selected];inward=[1000*(g0-fast_gap(r)) for r in selected];axes[0].plot(times,inward,label=label);axes[1].plot(times,[r['board_support_N'] for r in selected]);axes[2].plot(times,[r['loads_N']['ring'] for r in selected]);summary.append(dict(run=run,final_elapsed_s=rows[-1]['elapsed_s'],sampled_max_inward_mm=max(inward),final_inward_mm=inward[-1],windows=len(rows),supported_windows=sum(r['four_contact_support'] for r in rows),palm_contact_qualified=False))
axes[0].set_ylabel('Actual inward movement (mm)');axes[0].legend(fontsize=9);axes[1].set_ylabel('Board support (N)');axes[1].axhline(.65,color='black',ls='--',lw=1,label='Current advance gate');axes[1].legend(fontsize=9);axes[2].set_ylabel('Ring contact force (N)');axes[2].axhline(.3,color='black',ls='--',lw=1,label='Support threshold');axes[2].set_xlabel('Time since entry test began (simulated seconds)');axes[2].legend(fontsize=9)
for ax in axes:ax.grid(alpha=.25)
fig.suptitle('Palm-entry experiments — no firm grip qualified');fig.tight_layout();fig.savefig(P/'entry_trial_comparison.png',dpi=160);plt.close(fig);(P/'entry_trial_comparison.json').write_text(json.dumps(dict(trials=summary,scope='Sampled progress comparison, All four trials ended; none qualified a firm grip. Fast palm-only gap agrees with original complete-hand audit at three states per trial. No training.'),indent=2));print(summary)
