from fast_full_geometry import *
from itertools import product
g=GeometryCache();n=P/'checkpoint_inward_05';source=json.loads((n/'checkpoint_hold_result.json').read_text());s=source['last'];path=json.loads((P/'wrist_prefix4_checkpoint05_preflight.json').read_text());K=mat(s['knife_pose']);arm_bias=np.array(s['target_q'])[ids[:7]]-np.array(path['samples'][0]['arm_q']);bias=np.array(path['command_bias']);rows=[]
for i,node in enumerate(path['samples']):
 offsets=[np.full(5,-.01),np.full(5,.01),np.zeros(5)]
 if i in [0,20,40]:offsets=list(product([-.01,.01],repeat=5))+[np.zeros(5)]
 for offset in offsets:
  q=np.array(node['contact_q'])+bias;q[1:]+=offset;q=np.minimum(q,caps);a=g.check(np.array(node['arm_q'])+arm_bias,q,K);ok=bool(np.all(q>=0) and not a['self_intersections'] and not a['knife_nonhand_intersections'] and a['board_gap_m']>.003 and a['blade_gap_m']>.002);rows.append(dict(index=i,offset_rad=list(offset),passed=ok,geometry=a))
 print(i,all(r['passed'] for r in rows if r['index']==i),flush=True)
r=dict(passed=all(x['passed'] for x in rows),samples=rows,scope='Sampled envelope: independent corners at start/middle/end and diagonal extrema at all41nodes. Exact full-robot command check remains mandatory at every native control update.');(P/'wrist_prefix4_checkpoint05_envelope.json').write_text(json.dumps(r,indent=2));assert r['passed']
