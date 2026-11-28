"""Planning-only reduced hand friction cone; no simulator material mutation."""
import numpy as np
from scipy.optimize import linprog
from cooked_model import Model
PARTS=['palm','thumb','index','middle','ring','pinky']
CAPS=np.array([1.,1.,.3,.3,.3,.3]);STIFF=np.array([10.,10.,3.,3.,3.,3.])
def build(m,p,threshold=.00035):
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
  for theta in np.arange(8)*np.pi/4:
   f=-n+.55*(np.cos(theta)*u+np.sin(theta)*v);w.append(np.r_[f,np.cross(b-m.com,f)]);tor.append(J.T@f)
  contacts.append({'body':name,'part':part,'point':b.tolist(),'normal':n.tolist(),'gap_m':gap})
 A=np.array(w).T;T=np.array(tor).T;ng=len(contacts);G=np.kron(np.eye(ng),np.ones((1,8)));P=np.zeros((6,ng))
 for i,c in enumerate(contacts):P[PARTS.index(c['part']),i]=1
 g=np.array(p['cutting_pose'])[:3,:3].T@np.array([0,0,-m.mass*9.81]);return {'A':A,'T':T,'G':G,'P':P,'g':g,'q':q,'contacts':contacts,'audit':audit}
def analyze(m,p,force_scale=1.,part_min=None):
 part_min=np.array([.5,.5,.5,.5,.5,0.] if part_min is None else part_min)
 b=build(m,p);A,T,G,P,g,q=[b[k] for k in ['A','T','G','P','g','q']];names=['right_rh_thumb_cmc_yaw','right_rh_thumb_cmc_pitch']+['right_rh_'+f+'_mcp_pitch' for f in ['index','middle','ring','pinky']];limits=np.array([m.hand.kin.limits[n] for n in names]);torque_hi=np.minimum(CAPS,STIFF*(limits[:,1]-q));torque_lo=np.maximum(-CAPS,STIFF*(limits[:,0]-q))
 ncnt=len(b['contacts']);nw=A.shape[1];point=np.array([-.26,0,0]);cases=[('gravity',np.zeros(3)),('blade_up',np.array([0,1.,0])*force_scale),('blade_down',np.array([0,-1.,0])*force_scale),('side_plus',np.array([0,0,.5])*force_scale),('side_minus',np.array([0,0,-.5])*force_scale)];results=[]
 for name,f in cases:
  sol=linprog(np.ones(nw),A_eq=A,b_eq=-np.r_[g+f,np.cross(point-m.com,f)],A_ub=np.r_[T,-T,G,-P@G],b_ub=np.r_[torque_hi,-torque_lo,[20]*ncnt,-part_min],bounds=(0,None),method='highs');row={'case':name,'feasible':bool(sol.success)}
  if sol.success:row.update(normal_N=(G@sol.x).tolist(),part_normal_N=(P@G@sol.x).tolist(),joint_torque_Nm=(T@sol.x).tolist(),hand_command=(q+T@sol.x/STIFF).tolist())
  results.append(row)
 robust={'feasible':False}
 if all(row['feasible'] for row in results):
  ncase=len(cases);nv=nw*ncase+ncnt;eq=[];rhs=[];ub=[];bound=[]
  for i,(name,f) in enumerate(cases):
   E=np.zeros((6,nv));E[:,i*nw:(i+1)*nw]=A;eq.extend(E);rhs.extend(-np.r_[g+f,np.cross(point-m.com,f)]);E=np.zeros((ncnt,nv));E[:,i*nw:(i+1)*nw]=G;E[:,-ncnt:]=-np.eye(ncnt);eq.extend(E);rhs.extend([0.]*ncnt)
   for sign in [-1,1]:
    E=np.zeros((6,nv));E[:,i*nw:(i+1)*nw]=sign*T;ub.extend(E);bound.extend(torque_hi if sign==1 else -torque_lo)
  E=np.zeros((6,nv));E[:,-ncnt:]=-P;ub.extend(E);bound.extend(-part_min)
  sol=linprog(np.r_[np.full(nw*ncase,.00001),np.ones(ncnt)],A_eq=np.array(eq),b_eq=np.array(rhs),A_ub=np.array(ub),b_ub=np.array(bound),bounds=[(0,None)]*(nw*ncase)+[(0,20)]*ncnt,method='highs');robust={'feasible':bool(sol.success)}
  if sol.success:robust.update(normal_N=sol.x[-ncnt:].tolist(),part_normal_N=(P@sol.x[-ncnt:]).tolist(),reference_torque_Nm=(T@sol.x[:nw]).tolist(),hand_command=(q+T@sol.x[:nw]/STIFF).tolist())
 return {'scope':'Cooked-shape quasistatic friction-cone/actuator model, not native proof.','force_scale':force_scale,'contacts':b['contacts'],'cases':results,'robust':robust}
