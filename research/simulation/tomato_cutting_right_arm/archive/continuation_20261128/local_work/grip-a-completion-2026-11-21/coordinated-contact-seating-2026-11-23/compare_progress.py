from contact_control import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig,axes=plt.subplots(2,2,figsize=(11,7))
summary={}
for run,label in [('native_hybrid_prefix_01','Coordinated fingers'),('native_oriented_staged_02','With orientation feedback')]:
 n=P/run;rows=[json.loads(x) for x in (n/'palm_progress.jsonl').read_text().splitlines()];ids=json.loads((n/'joint_names.json').read_text())['actor_indices'];st=json.loads((n/'palm_measured_start.json').read_text());rel=np.linalg.inv(matrix(st['knife_pose']))@matrix(st['hand_pose']);initial=m.audit(rel[:3,:3],rel[:3,3],np.array(st['q'])[ids[7:]])['right_rh_hand_base_link']['handle']['distance_m'];samples=rows[::20]+[rows[-1]];gap=[]
 for s in samples:
  rel=np.linalg.inv(matrix(s['knife_pose']))@matrix(s['hand_pose']);gap.append(m.audit(rel[:3,:3],rel[:3,3],np.array(s['q'])[ids[7:]])['right_rh_hand_base_link']['handle']['distance_m'])
 t=np.array([r['elapsed_s'] for r in rows]);axes[0,0].plot([s['elapsed_s'] for s in samples],1000*(initial-np.array(gap)),label=label);axes[0,1].plot(t,np.rad2deg([r['knife_rotation_error_rad'] for r in rows]),label=label);axes[1,0].plot(t,[r['loads_N']['ring'] for r in rows],label=label);axes[1,1].plot(t,1000*np.array([r['knife_position_error_m'] for r in rows]),label=label);summary[run]=dict(last_elapsed_s=float(t[-1]),actual_inward_mm=float(1000*(initial-gap[-1])),palm_gap_mm=float(1000*gap[-1]),supported_windows=sum(s['four_contact_support'] for s in rows),windows=len(rows),final_palm_load_N=rows[-1]['loads_N']['palm'])
for ax,title in zip(axes.flat,['Actual movement toward palm (mm)','Knife orientation error (degrees)','Ring-finger contact force (N)','Knife position error (mm)']):
 ax.set_title(title);ax.set_xlabel('Elapsed simulated seconds');ax.grid(alpha=.25);ax.legend(fontsize=8)
axes[1,0].axhline(.3,color='red',ls='--',lw=1);fig.suptitle('Measured simulation progress — palm contact not yet established');fig.tight_layout();fig.savefig(P/'progress_comparison.png',dpi=150);(P/'progress_comparison.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
