"""Offline diagnostic against a native, settled two-finger support snapshot."""
from recruitment_screen import *
from wrench_model import build,CAPS,STIFF
from scipy.optimize import brentq,linprog
n=P/sys.argv[1];snapshot=json.loads((n/'supported_start_manifold.json').read_text());s=snapshot['state'];K=mat(s['knife_pose']);H=mat(s['hand_pose']);rel=np.linalg.inv(K)@H;q=np.array(s['q'])[ids[7:]];fit=q.copy()
for j,digit in [(4,'ring'),(5,'pinky')]:
 def gap(angle):
  z=fit.copy();z[j]=angle;return digit_gap(rel[:3,:3],rel[:3,3],z,digit)[0]-.00005
 fit[j]=brentq(gap,q[j]-.05,q[j]+.05)
c=dict(hand_rotation_in_knife=rel[:3,:3].tolist(),hand_root_in_knife_m=rel[:3,3].tolist(),joint_rad=fit.tolist(),cutting_pose=K.tolist());base=build(m,c,threshold=.0001);links=m.hand.transforms(fit);w=[];tor=[];contacts=[];matches=[]
for ct in s['contacts']:
 point=K[:3,:3].T@(np.array(ct['point'])-K[:3,3]);normal=K[:3,:3].T@np.array(ct['normal']);normal/=np.linalg.norm(normal);options=[x for x in base['contacts'] if x['part']==ct['part']];assert options;match=min(options,key=lambda x:np.linalg.norm(np.array(x['point'])-point));distance=float(np.linalg.norm(np.array(match['point'])-point));dot=float(normal@match['normal']);matches.append(dict(part=ct['part'],distance_m=distance,normal_dot=dot));assert distance<.001 and dot>.9,'Native mapping mismatch'
 name=match['body'];L=links[name];local=(rel[:3,:3]@L[:3,:3]).T@(point-rel[:3,3]-rel[:3,:3]@L[:3,3]);J=[]
 for j in range(6):
  z=fit.copy();z[j]+=1e-5;LL=m.hand.transforms(z)[name];pp=rel[:3,3]+rel[:3,:3]@(LL[:3,:3]@local+LL[:3,3]);J.append((pp-point)/1e-5)
 J=np.array(J).T;u=np.cross(normal,np.eye(3)[np.argmin(abs(normal))]);u/=np.linalg.norm(u);v=np.cross(normal,u)
 for angle in np.arange(8)*np.pi/4:
  f=-normal+.6*(np.cos(angle)*u+np.sin(angle)*v);w.append(np.r_[f,np.cross(point-m.com,f)]);tor.append(J.T@f)
 contacts.append(ct['part'])
A=np.array(w).T;T=np.array(tor).T;PG=np.zeros((6,len(w)));parts=['palm','thumb','index','middle','ring','pinky']
for i,part in enumerate(contacts):PG[parts.index(part),i*8:(i+1)*8]=1.
bb=[]
for ct in snapshot['board_contacts']:
 if ct['force_N']<=1e-6:continue
 assert abs(ct['separation_m'])<.0001 and ct['normal'][2]>.99
 point=K[:3,:3].T@(np.array(ct['point'])-K[:3,3]);normal=K[:3,:3].T@np.array(ct['normal']);u=K[:3,:3].T@np.array([1,0,0.]);v=K[:3,:3].T@np.array([0,1,0.])
 for angle in np.arange(8)*np.pi/4:
  f=normal+.6*(np.cos(angle)*u+np.sin(angle)*v);bb.append(np.r_[f,np.cross(point-m.com,f)])
Bmat=np.array(bb).T;nb=len(bb);nh=A.shape[1];A=np.c_[A,Bmat];T=np.c_[T,np.zeros((6,nb))];PG=np.c_[PG,np.zeros((6,nb))];br=np.r_[np.zeros(nh),np.ones(nb)];hi=np.minimum(CAPS,STIFF*(caps-fit));lo=np.maximum(-CAPS,-STIFF*fit);g=K[:3,:3].T@np.array([0,0,-m.mass*9.81]);sol=linprog(np.ones(nh+nb),A_eq=A,b_eq=-np.r_[g,[0,0,0]],A_ub=np.r_[T,-T,PG,-PG,br[None],-br[None]],b_ub=np.r_[hi,-lo,[4,8,4,4,4,4],-[0.,0.,0.,0.,.3,.3] if False else -np.array([0.,0.,0.,0.,.3,.3]),4.,-.65],bounds=(0,None),method='highs');result=dict(feasible=bool(sol.success),matches=matches,observed_contacts=s['contacts'],observed_board_contacts=snapshot['board_contacts'],scope='Diagnostic using recorded native contact points and normals. No simulator parameters changed; not validation of unseen poses.')
if sol.success:result.update(loads_N=(PG@sol.x).tolist(),board_N=float(br@sol.x),command=(fit+T@sol.x/STIFF).tolist())
(P/'native_manifold_calibration.json').write_text(json.dumps(result,indent=2));print(result['feasible'],matches)
