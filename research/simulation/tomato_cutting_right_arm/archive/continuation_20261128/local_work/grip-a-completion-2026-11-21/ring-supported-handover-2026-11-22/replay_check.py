from pathlib import Path
import sys,json,hashlib,numpy as np
P=Path(__file__).resolve().parent;OLD=P.parent/'corrected-grip-palm-path-2026-11-22';sys.path.insert(0,str(OLD));from palm_planner import matrix,interpolated,m,validate
for f,h in json.loads((OLD/'final_artifact_hashes.json').read_text()).items():assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==h,f
n=OLD/'native_palm_03';s=json.loads((n/'palm_result.json').read_text())['samples'];route=json.loads((n/'palm_live_route.json').read_text())['samples'];ids=json.loads((n/'joint_names.json').read_text())['actor_indices'];rows=[]
for j in [0,20,60,90,105,107,112]:
 row=s[j];u=row['path_s']/.5;k=min(int(u),len(route)-2);candidate=interpolated(route[k]['candidate'],route[k+1]['candidate'],u-k);K=matrix(row['knife_pose']);lift=-min((np.concatenate(m.handle+m.blade)@K[:3,:3].T+K[:3,3])[:,2]);K[2,3]+=lift;candidate['cutting_pose']=K.tolist();r=validate(candidate,np.array(row['q'])[ids[:7]]);r.update(source_sample=j,elapsed_s=row['elapsed_s'],grounding_correction_m=float(lift));rows.append(r);print(j,r['passed'],r['audit'].get('minimum_environment_clearance_m'),flush=True)
(P/'replay_geometry_checks.json').write_text(json.dumps(dict(samples=rows,passed=all(r['passed'] for r in rows),scope='Retrospective validation of knife-relative target candidates; not a native correction outcome.'),indent=2))
