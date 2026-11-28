from contact_control import *
from wrench_model import build
nodes=json.loads((P/'margin_route_v4_nodes.json').read_text())['samples'];rows=[]
for i,node in enumerate(nodes):
 c=node['candidate'];K=np.array(c['cutting_pose']);b=build(m,c,threshold=.0001);contacts=[]
 for ct in b['contacts']:
  n=K[:3,:3]@ct['normal'];z=float(np.clip(n[2],-1,1));span=.6*np.sqrt(max(0,1-z*z));contacts.append(dict(part=ct['part'],vertical_force_per_normal_N=[-z-span,-z+span],guaranteed_downward=bool(-z+span<0),guaranteed_upward=bool(-z-span>0)))
 rows.append(dict(index=i,contacts=contacts))
 if i%100==0:print(i,flush=True)
(P/'vertical_force_authority_audit.json').write_text(json.dumps(dict(samples=rows,scope='Offline friction-cone direction bounds only with existing mu=0.6, nominal contact normals. Does not assume tangential forces are independently controllable or establish native incremental response.'),indent=2))
