"""Offline angular-resolution check; physical friction coefficient stays 0.6."""
import numpy as np
from scipy.optimize import linprog
from cooked_model import Model
PARTS=['palm','thumb','index','middle','ring','pinky']
CAPS=np.array([1.,1.,.3,.3,.3,.3]);STIFF=np.array([10.,10.,3.,3.,3.,3.])
def build(m,p,threshold=.00035,rays=32):
 r=np.array(p['hand_rotation_in_knife']);t=np.array(p['hand_root_in_knife_m']);q=np.array(p['joint_rad']);audit=m.audit(r,t,q);links=m.hand.transforms(q);contacts=[];w=[];tor=[]
 for name,c in audit.items():
  d=c['handle'];gap=d['distance_m']
  if gap>threshold:continue
  if gap<1e-7 or c['handle_overlap_radius_m']>1e-6:raise ValueError(('Overlapping/undefined normal',name,gap))
  a=np.array(d['a_m']);b=np.array(d['b_m']);n=(a-b)/gap;part='palm' if 'hand_base_link' in name else name.removeprefix('right_rh_').split('_')[0]
  if part not in PARTS:continue
  l=links[name];local=(r@l[:3,:3]).T@(a-t-r@l[:3,3]);J=[]
  for j in range(6):
   qq=q.copy();qq[j]+=1e-5;ll=m.hand.transforms(qq)[name];point=t+r@(ll[:3,:3]@local+ll[:3,3]);J.append((point-a)/1e-5)
  J=np.array(J).T;u=np.cross(n,np.eye(3)[np.argmin(abs(n))]);u/=np.linalg.norm(u);v=np.cross(n,u)
  for theta in np.arange(rays)*2*np.pi/rays:
   f=-n+.6*(np.cos(theta)*u+np.sin(theta)*v);w.append(np.r_[f,np.cross(b-m.com,f)]);tor.append(J.T@f)
  contacts.append({'body':name,'part':part,'point':b.tolist(),'normal':n.tolist(),'gap_m':gap})
 A=np.array(w).T;T=np.array(tor).T;ng=len(contacts);G=np.kron(np.eye(ng),np.ones((1,rays)));P=np.zeros((6,ng))
 for i,c in enumerate(contacts):P[PARTS.index(c['part']),i]=1
 g=np.array(p['cutting_pose'])[:3,:3].T@np.array([0,0,-m.mass*9.81]);return {'A':A,'T':T,'G':G,'P':P,'g':g,'q':q,'contacts':contacts,'audit':audit}
