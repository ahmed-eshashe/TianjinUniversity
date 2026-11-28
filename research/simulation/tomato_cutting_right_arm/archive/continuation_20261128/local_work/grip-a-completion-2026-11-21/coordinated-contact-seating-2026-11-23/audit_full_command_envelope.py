from contact_control import *
from clearance_cache import ClearanceCache
source=json.loads((P/'margin_route_v4_nodes.json').read_text());assert source['passed'];checker=ClearanceCache();rows=[]
for i,node in enumerate(source['samples']):
 c=node['candidate'];q=np.array(c['joint_rad']);cmd=q+node['allocation']['preload_rad'];cmd[4]=q[4]-.028;cmd[5]=min(limits[5,1],q[5]+.001);caps=limits[:,1].copy();caps[1]=.315;caps[2:4]=np.minimum(1.45,q[2:4]+.1);l=checker.check(c,cmd);r=dict(index=i,command_rad=cmd.tolist(),loaded=l,within_absolute_command_caps=bool(np.all(cmd<=caps+1e-9)),passed=bool(l['passed'] and np.all(cmd<=caps+1e-9)));rows.append(r)
 if not r['passed'] or i%30==0:print(i,r['passed'],flush=True)
 if i%30==0:
  t=P/'full_command_envelope_partial.tmp';t.write_text(json.dumps(dict(samples=rows),indent=2));t.replace(P/'full_command_envelope_partial.json')
(P/'full_command_envelope_audit.json').write_text(json.dumps(dict(samples=rows,passed=all(r['passed'] for r in rows),scope='Offline nominal allocated thumb/index/middle command with worst existing ring preload and bounded pinky bias. Not full Cartesian product of all feedback commands, not native qualification.'),indent=2))
