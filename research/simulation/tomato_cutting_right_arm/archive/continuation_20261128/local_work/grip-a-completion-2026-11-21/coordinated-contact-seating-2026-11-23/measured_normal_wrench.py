"""Offline diagnostic wrench model using recorded contact directions; never changes physics."""
from contact_control import *
from wrench_model import build,PARTS

def measured_build(model,c,state,threshold=.0001):
 base=build(model,c,threshold=threshold);K=matrix(state['knife_pose']);r=np.array(c['hand_rotation_in_knife']);t=np.array(c['hand_root_in_knife_m']);q=np.array(c['joint_rad']);links=model.hand.transforms(q);contacts=[];w=[];tor=[];matches=[]
 for ct in state['contacts']:
  if ct['force_N']<=.05:continue
  b=K[:3,:3].T@(np.array(ct['point'])-K[:3,3]);n=K[:3,:3].T@np.array(ct['normal']);n/=np.linalg.norm(n);options=[x for x in base['contacts'] if x['part']==ct['part']];assert options,'Unmapped measured contact';match=min(options,key=lambda x:np.linalg.norm(np.array(x['point'])-b));distance=float(np.linalg.norm(np.array(match['point'])-b));dot=float(n@np.array(match['normal']));assert distance<.001 and dot>.9,'Measured contact mapping outside diagnostic bound';name=match['body'];l=links[name];a=b+np.array(match['normal'])*match['gap_m'];local=(r@l[:3,:3]).T@(a-t-r@l[:3,3]);J=[]
  for j in range(6):
   qq=q.copy();qq[j]+=1e-5;ll=model.hand.transforms(qq)[name];point=t+r@(ll[:3,:3]@local+ll[:3,3]);J.append((point-a)/1e-5)
  J=np.array(J).T;u=np.cross(n,np.eye(3)[np.argmin(abs(n))]);u/=np.linalg.norm(u);v=np.cross(n,u)
  for theta in np.arange(8)*np.pi/4:
   f=-n+.6*(np.cos(theta)*u+np.sin(theta)*v);w.append(np.r_[f,np.cross(b-model.com,f)]);tor.append(J.T@f)
  contacts.append(dict(body=name,part=ct['part'],point=b.tolist(),normal=n.tolist()));matches.append(dict(part=ct['part'],distance_m=distance,normal_dot=dot))
 assert set(x['part'] for x in contacts)>={'thumb','index','middle','ring'}
 A=np.array(w).T;T=np.array(tor).T;G=np.kron(np.eye(len(contacts)),np.ones((1,8)));partmap=np.zeros((6,len(contacts)))
 for i,ct in enumerate(contacts):partmap[PARTS.index(ct['part']),i]=1
 return dict(base,A=A,T=T,G=G,P=partmap,contacts=contacts,measured_matches=matches)
