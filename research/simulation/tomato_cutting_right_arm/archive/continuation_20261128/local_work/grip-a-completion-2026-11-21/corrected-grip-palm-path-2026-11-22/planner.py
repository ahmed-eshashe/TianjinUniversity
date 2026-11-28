from pathlib import Path
import sys,json,numpy as np
from scipy.spatial.transform import Rotation,Slerp
P=Path(__file__).resolve().parent;O=P.parent/'knife-orientation-feedback-2026-11-22';F=P.parent/'palm-force-clearance-2026-11-22';sys.path.insert(0,str(F))
from search import m,refit,validate
from bridge import interpolated
old=json.loads((F/'repaired_sampled_route.json').read_text())['samples']
def matrix(p):
 t=np.eye(4);t[:3,:3]=Rotation.from_quat(p[3:]).as_matrix();t[:3,3]=p[:3];return t

def coarse(state,ids):
 K=matrix(state['knife_pose']);H=matrix(state['hand_pose']);rel=np.linalg.inv(K)@H;live=dict(hand_rotation_in_knife=rel[:3,:3].tolist(),hand_root_in_knife_m=rel[:3,3].tolist(),joint_rad=np.array(state['q'])[ids[7:]].tolist(),cutting_pose=K.tolist());base=old[0]['candidate'];rd=rel[:3,:3]@np.array(base['hand_rotation_in_knife']).T;td=rel[:3,3]-base['hand_root_in_knife_m'];kd=K@np.linalg.inv(base['cutting_pose']);seed=np.array(state['q'])[ids[:7]];rows=[]
 for i,node in enumerate(old[:5]):
  w=1-i/4;c=dict(node['candidate']);c['hand_rotation_in_knife']=(Slerp([0,1],Rotation.from_matrix([np.eye(3),rd]))(w).as_matrix()@np.array(c['hand_rotation_in_knife'])).tolist();c['hand_root_in_knife_m']=(np.array(c['hand_root_in_knife_m'])+w*td).tolist();c['joint_rad']=(np.array(c['joint_rad'])+w*(np.array(live['joint_rad'])-base['joint_rad'])).tolist();T=np.eye(4);T[:3,:3]=Slerp([0,1],Rotation.from_matrix([np.eye(3),kd[:3,:3]]))(w).as_matrix();T[:3,3]=w*kd[:3,3];kk=T@np.array(c['cutting_pose']);kk[2,3]=-min((np.concatenate(m.handle+m.blade)@kk[:3,:3].T)[:,2]);c['cutting_pose']=kk.tolist();c=refit(c);r=validate(c,seed);r['original_index']=i;rows.append(r)
  if not r['passed']:break
  seed=r['audit']['arm_q']
 return dict(samples=rows,complete=len(rows)==5 and all(x['passed'] for x in rows))

def densify(nodes):
 rows=[nodes[0]];seed=nodes[0]['audit']['arm_q'];stop=False
 for segment,(a,b) in enumerate(zip(nodes,nodes[1:])):
  for f in [.25,.5,.75,1.]:
   c=interpolated(a['candidate'],b['candidate'],f);r=validate(c,seed)
   if not r['passed']:r=validate(refit(c),seed)
   r.update(segment=segment,fraction=f);rows.append(r);print('DENSE',segment,f,r['passed'],flush=True)
   if not r['passed']:stop=True;break
   seed=r['audit']['arm_q']
  if stop:break
 return dict(samples=rows,complete=not stop and len(rows)==17,native_validated=False)
if __name__=='__main__':
 nodes=json.loads((P/'adapted_prefix_v3.json').read_text());assert nodes['complete'];d=densify(nodes['samples']);(P/'dense_prefix.json').write_text(json.dumps(d,indent=2))
 if d['complete']:(P/'adapted_dense_route.json').write_text(json.dumps(dict(samples=d['samples']+old[5:],native_validated=False,executable=False,reused_suffix_samples=len(old[5:]),scope='Measured corrected-grip prefix; all 17 prefix samples checked, original suffix unchanged. Native execution unqualified.'),indent=2))
