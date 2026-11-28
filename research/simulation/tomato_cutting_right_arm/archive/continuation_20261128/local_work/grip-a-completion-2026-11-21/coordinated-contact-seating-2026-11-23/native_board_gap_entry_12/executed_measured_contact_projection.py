"""Project finger contacts using measured wrist/knife poses, separately from arm goal."""
from fast_extended_contact_target import *
def project(state,ids):
 K=matrix(state['knife_pose']);H=matrix(state['hand_pose']);grounding=-min((np.concatenate(m.handle+m.blade)@K[:3,:3].T+K[:3,3])[:,2]);assert abs(grounding)<.0002;K[2,3]+=grounding;rel=np.linalg.inv(K)@H;c=dict(cutting_pose=K.tolist(),hand_rotation_in_knife=rel[:3,:3].tolist(),hand_root_in_knife_m=rel[:3,3].tolist(),joint_rad=np.array(state['q'])[ids[7:]].tolist());r=fast_checked(c,np.array(state['q'])[ids[:7]]);r['grounding_m']=float(grounding);return r
if __name__=='__main__':
 from seating_force_targets import solve
 n=P/'native_continuous_pressure_entry_06';rows=[json.loads(x) for x in (n/'palm_progress.jsonl').read_text().splitlines()];ids=json.loads((n/'joint_names.json').read_text())['actor_indices'];chosen=sorted(set(np.linspace(0,len(rows)-1,9).astype(int).tolist()+list(range(len(rows)-33,len(rows),4))));checks=[]
 for i in chosen:
  s=rows[i];r=project(s,ids);a=solve(r['candidate'],[0,1.37,.78,.6,.55,0]) if r['passed'] else None;r['allocation']=a;r['source_sample']=i;r['elapsed_s']=s['elapsed_s'];r['ring_projection_minus_planned_ff_rad']=float(r['candidate']['joint_rad'][4]-s['feedforward_rad'][4]);r['passed']=bool(r['passed'] and a and a['feasible']);checks.append(r);print(i,r['passed'],r['ring_projection_minus_planned_ff_rad'],flush=True)
 (P/'measured_contact_projection_audit.json').write_text(json.dumps(dict(samples=checks,passed=len(checks)==len(chosen) and all(x['passed'] for x in checks),scope='Offline measured-pose finger projection; not native proof'),indent=2))
