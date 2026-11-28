"""Bounded independent geometry seeds; native validation remains mandatory."""
import json,subprocess,os
from pathlib import Path
R=Path(__file__).resolve().parent
base=(R/'refine_route_terminal.py').read_text()
rows=[]
for i,(seed,shift,angle,meta) in enumerate([('cooked_candidate',-.015,-.2,False),('cooked_candidate',-.015,.2,False),('cooked_candidate',0,-.35,False),('cooked_candidate',0,.35,False),('route_terminal_candidate',-.015,0,True),('route_terminal_candidate',-.03,0,True),('route_terminal_candidate',0,-.15,True),('route_terminal_candidate',0,.15,True)]):
 tag=f'search_wrap_{i:02d}';s=base.replace("R/'route_terminal_seed.json'",f"R/'{seed}.json'").replace("R/'route_terminal_candidate.json').write_text",f"R/'{tag}.json').write_text").replace("q0=np.array(a['joint_rad']);x0=", f"q0=np.array(a['joint_rad']);t0[0]+={shift};r0=Rot.from_rotvec([{angle},0,0]).as_matrix()@r0;x0=").replace("distance_m']-.00005","distance_m']-.0002").replace('.000005-np.array','.00015-np.array').replace('>180','>45').replace('bounded 180-second','bounded 45-second')
 if meta:s=s.replace("targets=['right_rh_hand_base_link','right_rh_thumb_distal']", "targets=['right_rh_hand_base_link','right_rh_thumb_distal','right_rh_thumb_metacarpals']")
 (R/(tag+'.py')).write_text(s)
 with (R/(tag+'.log')).open('w') as log:res=subprocess.run([os.sys.executable,str(R/(tag+'.py'))],stdout=log,stderr=log,timeout=70)
 if res.returncode:rows.append(dict(tag=tag,error=res.returncode));continue
 from cooked_model import Model
 from wrench_model import analyze
 if i==0:m=Model()
 p=json.loads((R/(tag+'.json')).read_text());row=dict(tag=tag,geometry_objective=p['objective'],self_collisions=p['cross_digit_intersections'])
 try:
  w=analyze(m,p,part_min=[.5,.5,.5,.5,.5,0]);(R/(tag+'_wrench.json')).write_text(json.dumps(w,indent=2));row.update(cases=[(x['case'],x['feasible']) for x in w['cases']],robust=w['robust']['feasible'])
 except Exception as e:row['error']=repr(e)
 rows.append(row);(R/'search_wraps_results.json').write_text(json.dumps(rows,indent=2));print(row,flush=True)
