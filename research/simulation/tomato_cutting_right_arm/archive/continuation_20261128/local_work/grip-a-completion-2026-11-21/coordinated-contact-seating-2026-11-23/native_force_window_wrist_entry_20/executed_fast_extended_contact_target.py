"""Try independent contact roots, then retain complete original validation."""
from orientation_target import *
from polish_contacts_extended import polish

def fast_checked(c,seed):
 fitted,records=polish(c);r=validate(fitted,seed);r['refit_method']='independent contact roots';r['contact_root_records']=records
 if not r['passed']:
  fast_failure=r;r=validate(refit(c),seed);r['refit_method']='original nonlinear fallback';r['fast_failure']=fast_failure
 return r

if __name__=='__main__':
 import time
 source=json.loads((P/'wrist_tracking_sparse_replay.json').read_text());n=P/'native_oriented_staged_02';rows=[json.loads(x) for x in (n/'palm_progress.jsonl').read_text().splitlines()];path=json.loads((n/'palm_live_route.json').read_text())['samples'];checks=[]
 for x in source['samples']:
  s=rows[x['source_sample']];u=s['path_fraction']*(len(path)-1);k=min(int(u),len(path)-2);nom=interpolated(path[k]['candidate'],path[k+1]['candidate'],u-k);c=dict(x['candidate'],joint_rad=nom['joint_rad']);start=time.monotonic();r=fast_checked(c,x['audit']['arm_q']);r['elapsed_wall_s']=time.monotonic()-start;r['source_sample']=x['source_sample'];r['joint_difference_from_nonlinear_rad']=(np.array(r['candidate']['joint_rad'])-x['candidate']['joint_rad']).tolist();cmd=np.array(r['candidate']['joint_rad'])+s['bias_rad'];cmd[1]=min(.315,cmd[1]);r['loaded_clearance']=command_clearance(r['candidate'],cmd);r['passed']=bool(r['passed'] and r['loaded_clearance']['passed']);checks.append(r);print(r['source_sample'],r['passed'],r['refit_method'],r['elapsed_wall_s'],flush=True)
 (P/'fast_extended_contact_target_audit.json').write_text(json.dumps(dict(samples=checks,passed=len(checks)==7 and all(x['passed'] for x in checks),scope='Alternative planner targets; complete original validation retained; not native-qualified'),indent=2))
