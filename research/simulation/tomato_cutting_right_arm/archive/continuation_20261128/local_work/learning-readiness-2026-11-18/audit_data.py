from pathlib import Path
import json,zipfile,hashlib
import numpy as np
roots=[Path('/home/omen/Documents/Codex/experiments'),Path('/home/omen/teamwork_projects/tomato_cutting_right_arm')]
rows=[]
for root in roots:
 for p in sorted(root.rglob('demonstration*.npz')):
  row={'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
  with zipfile.ZipFile(p) as z:
   headers={}
   for n in z.namelist():
    with z.open(n) as f:
     version=np.lib.format.read_magic(f)
     shape,order,dtype=(np.lib.format.read_array_header_1_0 if version == (1,0) else np.lib.format.read_array_header_2_0)(f)
     headers[n]={'shape':shape,'dtype':str(dtype),'uncompressed_bytes':z.getinfo(n).file_size}
   row['arrays']=headers
  with np.load(p,allow_pickle=False) as d:
   t=d['sim_s'];q=d['q'];qd=d['qd'];prev=d['previous_target'];target=d['target'];delta=target-prev
   row.update(count=len(t),start_s=float(t[0]),end_s=float(t[-1]),uniform_20hz=bool(np.allclose(np.diff(t),.05,atol=1e-7)),command_chain=bool(np.allclose(prev[1:],target[:-1])),finite_commands=bool(all(np.isfinite(x).all() for x in [t,q,qd,prev,target])),max_delta_per_joint=np.abs(delta).max(0).tolist(),within_old_bounds=bool((np.abs(delta)<=np.array([.04]*7+[.02]*6)+1e-6).all()))
  for name in ['demonstration_metadata.json','result.json','configuration.json']:
   f=p.parent/name
   if f.exists():
    v=json.loads(f.read_text())
    row[name]=v if name=='demonstration_metadata.json' else ({'success':v.get('success')} if name=='result.json' else {'args':v.get('args'),'source_hash':v.get('source_hash')})
  rows.append(row)
out=Path(__file__).resolve().parent
(out/'data_inventory.json').write_text(json.dumps(rows,indent=2))
for r in rows:print(Path(r['path']).parent.relative_to(roots[0]),'MiB',round(r['bytes']/2**20,1),'samples',r['count'],'success',r.get('result.json'),'20Hz',r['uniform_20hz'],'chain',r['command_chain'],'bounds',r['within_old_bounds'])
print('TOTAL',len(rows),'GiB',sum(r['bytes'] for r in rows)/2**30,'SAMPLES',sum(r['count'] for r in rows),'UNIQUE',len(set(r['sha256'] for r in rows)))
