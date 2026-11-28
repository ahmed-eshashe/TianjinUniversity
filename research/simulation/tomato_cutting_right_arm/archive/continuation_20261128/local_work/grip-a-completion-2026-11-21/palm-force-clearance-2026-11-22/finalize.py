from pathlib import Path
import json,hashlib,numpy as np
P=Path(__file__).resolve().parent;OLD=P.parent/'palm-seating-transition-2026-11-22'
bridge=json.loads((P/'bridge_results.json').read_text());tail=json.loads((P/'tail_results.json').read_text());assert bridge['complete'] and tail['complete']
original=json.loads((OLD/'dense_route_v4.json').read_text())['samples'];prefix=original[:-1];assert all(x['passed'] for x in prefix)
rows=prefix+bridge['samples']+tail['samples'];assert all(x['passed'] for x in rows)
start=json.loads((OLD/'assembled_route.json').read_text())['nodes'][0];route=[start]+rows
checks={};bad=[]
for mf in [OLD/'frozen_hashes.json',OLD/'previous_artifact_hashes.json',P.parent/'ring-support-stability-2026-11-22/final_artifact_hashes.json',OLD/'final_artifact_hashes.json']:
 d=json.loads(mf.read_text());checks[str(mf)]=len(d)
 for f,h in d.items():
  q=Path(f);q=q if q.is_absolute() else mf.parent/q
  if hashlib.sha256(q.read_bytes()).hexdigest()!=h:bad.append(str(q))
assert not bad
q=np.array([x['candidate']['joint_rad'] for x in route]);arm=np.array([x['audit']['arm_q'] for x in route]);selected=next(x for x in json.loads((P/'search_results.json').read_text()) if x['passed'])
metrics=dict(scope='Offline finite sampled geometry and static-force validation only; not an executable or native-validated trajectory.',route_samples=len(route),reused_prefix_samples=len(prefix),new_bridge_samples=len(bridge['samples']),new_tail_samples=len(tail['samples']),all_samples_passed=True,minimum_environment_clearance_m=min(x['audit']['minimum_environment_clearance_m'] for x in route),bridge_minimum_environment_clearance_m=min(x['audit']['minimum_environment_clearance_m'] for x in bridge['samples']),final_palm_gap_m=route[-1]['audit']['actual_palm_gap_m'],max_neighbor_hand_joint_delta_rad=float(np.max(abs(np.diff(q,axis=0)))),max_neighbor_arm_joint_delta_rad=float(np.max(abs(np.diff(arm,axis=0)))),selected_detour_axis=selected['axis'],selected_detour_deg=selected['angle_deg'],selected_pose_environment_clearance_m=selected['audit']['minimum_environment_clearance_m'],preservation_manifest_entries=sum(checks.values()),preservation_mismatches=bad,training_started=False,native_simulation_started=False,demonstration_collection_started=False,baseline_physics_safety_limits_changed=False)
(P/'VALIDATION.json').write_text(json.dumps(metrics,indent=2));(P/'repaired_sampled_route.json').write_text(json.dumps(dict(scope=metrics['scope'],executable=False,native_validated=False,samples=route),indent=2))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig,ax=plt.subplots(1,2,figsize=(11,4));indices=np.arange(len(route));boundary=len(prefix)+1
ax[0].plot(indices,[x['audit']['actual_palm_gap_m']*1000 for x in route],color='#26778c');ax[0].set_ylabel('Palm–handle gap (mm)');ax[0].set_title('Sampled path reaches the palm target')
ax[1].plot(indices,[x['audit']['minimum_environment_clearance_m']*1000 for x in route],color='#26778c');ax[1].axhline(1,color='#ad442c',linestyle='--',label='Existing 1 mm planning threshold');ax[1].set_ylabel('Minimum environment clearance (mm)');ax[1].set_title('Robot clearance from board and counter');ax[1].legend(fontsize=8)
for a in ax:a.axvspan(boundary,boundary+15,color='#ffb84c',alpha=.25);a.set_xlabel('Validated sample index (not time)');a.spines[['top','right']].set_visible(False)
fig.suptitle('Repaired force-support section — offline checks only');fig.text(.5,.01,'Shaded region: wrist detour. Native execution and between-sample dynamics remain unvalidated.',ha='center',fontsize=9);fig.tight_layout(rect=[0,.04,1,.95]);fig.savefig(P/'offline_validation.png',dpi=160)
print(json.dumps(metrics,indent=2))
