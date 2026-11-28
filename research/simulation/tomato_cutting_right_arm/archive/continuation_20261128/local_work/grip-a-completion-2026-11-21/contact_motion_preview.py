import json,numpy as np
from scipy.spatial.transform import Rotation
from scipy.optimize import lsq_linear
from cooked_model import Model,R
m=Model();x=json.loads((R/'cage_balanced_closure_21/result.json').read_text())['samples'][69]
def matrix(p):
 t=np.eye(4);t[:3,:3]=Rotation.from_quat(p[3:]).as_matrix();t[:3,3]=p[:3];return t
K=matrix(x['knife_pose']);H=matrix(x['hand_pose']);T=np.linalg.inv(K)@H;r=T[:3,:3];t=T[:3,3];q=np.array(x['actual_q'][7:]);a=m.audit(r,t,q);links=m.hand.transforms(q);rows=[];normals=[];points=[]
for part in ['thumb','index','middle','ring','pinky']:
 name='right_rh_'+part+'_distal';d=a[name]['handle'];pt=np.array(d['a_m']);n=K[:3,:3].T@np.array(x['mean_normals'][['palm','thumb','index','middle','ring','pinky'].index(part)]);l=links[name];local=(r@l[:3,:3]).T@(pt-t-r@l[:3,3]);J=[]
 for j in range(6):
  qq=q.copy();qq[j]+=1e-5;ll=m.hand.transforms(qq)[name];p=t+r@(ll[:3,:3]@local+ll[:3,3]);J.append((p-pt)/1e-5)
 rows.append(np.array(J).T);normals.append(n);points.append(np.array(d['b_m']))
palm=a['right_rh_hand_base_link']['handle'];direction=np.array(palm['a_m'])-np.array(palm['b_m']);direction/=np.linalg.norm(direction);v=.002*direction
out={'palm_direction_knife':direction.tolist(),'target_translation_m_s':v.tolist(),'variants':{}}
for mode in ['stick','normal']:
 A=np.concatenate(rows) if mode=='stick' else np.array([n@J for n,J in zip(normals,rows)]);b=np.tile(v,5) if mode=='stick' else np.array([n@v for n in normals]);sol=lsq_linear(np.r_[A,np.eye(6)*.001],np.r_[b,np.zeros(6)],bounds=(-.05,.05));out['variants'][mode]={'qdot_rad_s':sol.x.tolist(),'contact_velocity_residual_m_s':(A@sol.x-b).tolist()}
(R/'contact_motion_preview.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
