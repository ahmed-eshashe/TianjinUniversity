"""Offline acquisition-order feasibility. Unselected fingers remain unacquired from an open start."""
from recruitment_screen import *
from motion_wrench_v1 import build
from wrench_model_mu04 import CAPS,STIFF
from scipy.optimize import linprog
from scipy.spatial import ConvexHull
def check(c,native_board=None,required_parts=('thumb','index','middle','ring','pinky')):
 K=np.array(c['cutting_pose']);caps=np.array([m.hand.kin.limits[n][1] for n in ['right_rh_thumb_cmc_yaw','right_rh_thumb_cmc_pitch']+['right_rh_'+d+'_mcp_pitch' for d in ['index','middle','ring','pinky']]]);caps[1]=.315;caps[2:4]=np.minimum(1.45,np.array(c['joint_rad'])[2:4]+.1)
 b=build(m,c,threshold=.0001);A,T,G,PG,g,q=b['A'],b['T'],b['G'],b['P']@b['G'],b['g'],b['q'];normals={x['part']:x['normal'] for x in b['contacts']};opposition=float(np.array(normals.get('thumb',[0,0,0]))@normals.get('index',[0,0,0]));lo=np.maximum(-CAPS,STIFF*(np.zeros(6)-q));hi=np.minimum(CAPS,STIFF*(caps-q));lo[1:4]=np.maximum(lo[1:4],0.);zlo=q.copy();zhi=q.copy();zlo[4]-=1e-5;zhi[4]+=1e-5;R=np.array(c['hand_rotation_in_knife']);t=np.array(c['hand_root_in_knife_m']);closing_sign=-np.sign(digit_gap(R,t,zhi,'ring')[0]-digit_gap(R,t,zlo,'ring')[0]);lo[4]=max(lo[4],0.) if closing_sign>0 else max(lo[4],-.028*3);hi[4]=hi[4] if closing_sign>0 else min(hi[4],0.);results=[]
 for on_board in [True,False]:
  AA=A.copy();TT=T.copy();PP=PG.copy();br=None;allowed=b['motion_allowed'].tolist();board_motion=[]
  if on_board:
   verts=np.concatenate(m.handle+m.blade);world=verts@K[:3,:3].T+K[:3,3];low=np.flatnonzero(world[:,2]<=world[:,2].min()+1e-7);n=K[:3,:3].T@np.array([0,0,1.]);tx=K[:3,:3].T@np.array([1.,0,0]);ty=K[:3,:3].T@np.array([0,1.,0]);forces=[n+.6*(np.cos(a)*tx+np.sin(a)*ty) for a in np.arange(8)*np.pi/4];BB=np.array([np.r_[f,np.cross(verts[i]-m.com,f)] for i in low for f in forces]).T;nb=BB.shape[1]
   if native_board is not None:
    assert np.max(abs(K-mat(native_board['knife_pose'])))<1e-10,'Observed board manifold only valid for this fixed knife pose'
    bb=[];bounds=np.array(json.loads((W/'scene_config.json').read_text())['board_world_bounds']);observed=[]
    for ct in native_board['contacts']:
     if ct['force_N']<=1e-6:continue
     point=np.array(ct['point']);normal=np.array(ct['normal']);assert abs(ct['separation_m'])<.0001 and normal[2]>.99,'Native board contact mapping rejected';assert np.all(point[:2]>bounds[0,:2]+.001) and np.all(point[:2]<bounds[1,:2]-.001),'Board footprint rejected';local=K[:3,:3].T@(point-K[:3,3]);assert min(float(np.max(ConvexHull(v).equations[:,:3]@local+ConvexHull(v).equations[:,3])) for v in m.handle+m.blade)<.0001,'Observed point outside knife collision geometry';nn=K[:3,:3].T@normal;nn/=np.linalg.norm(nn);u=np.cross(nn,np.eye(3)[np.argmin(abs(nn))]);u/=np.linalg.norm(u);vv=np.cross(nn,u)
     for angle in np.arange(8)*np.pi/4:
      force=nn+.6*(np.cos(angle)*u+np.sin(angle)*vv);bb.append(np.r_[force,np.cross(local-m.com,force)])
     observed.append(ct)
    assert observed,'No active native board contacts';BB=np.array(bb).T;nb=BB.shape[1]
   board_allowed=np.ones(nb,dtype=bool)
   if native_board is None and 'motion_next' in c:
    nextK=np.array(c['motion_next']['cutting_pose'])
    for vi,vertex_index in enumerate(low):
     velocity=nextK[:3,:3]@verts[vertex_index]+nextK[:3,3]-world[vertex_index];velocity[2]=0.;length=np.linalg.norm(velocity)
     if length>1e-8:
      desired=K[:3,:3].T@(-velocity/length);rays=BB[:3,vi*8:(vi+1)*8]-n[:,None];rays/=np.linalg.norm(rays,axis=0);keep=np.argsort(desired@rays)[-2:];board_allowed[vi*8:(vi+1)*8]=False;board_allowed[vi*8+keep]=True
     board_motion.append(dict(vertex_index=int(vertex_index),tangent_step_m=velocity.tolist(),sliding_hypothesis=bool(length>1e-8)))
   allowed+=board_allowed.tolist()
   AA=np.c_[A,BB];TT=np.c_[T,np.zeros((6,nb))];PP=np.c_[PG,np.zeros((6,nb))];br=np.r_[np.zeros(A.shape[1]),np.ones(nb)]
  ub=np.r_[TT,-TT,PP,-PP];rhs=np.r_[hi,-lo,[4,8,4,4,4,4],-np.array([.35 if b['audit']['right_rh_hand_base_link']['handle']['distance_m']<.0001 else 0.]+[(1.1 if part in ('index','middle') else .6) if part in required_parts else 0. for part in ['thumb','index','middle','ring','pinky']])]
  if br is not None:ub=np.r_[ub,br[None],-br[None]];rhs=np.r_[rhs,4.,-.65]
  sol=linprog(np.ones(AA.shape[1]),A_eq=AA,b_eq=-np.r_[g,[0,0,0]],A_ub=ub,b_ub=rhs,bounds=[(0,None) if a else (0,0) for a in allowed],method='highs');r=dict(on_board=on_board,feasible=bool(sol.success),opposition=opposition,contacts=b['contacts'],message=sol.message,board_source='observed_native_manifold' if on_board and native_board is not None else 'geometric_lowest_vertices',observed_board_contacts=observed if on_board and native_board is not None else [])
  if sol.success:r.update(loads_N=(PP@sol.x).tolist(),torque_Nm=(TT@sol.x).tolist(),command=(q+TT@sol.x/STIFF).tolist(),board_normal_N=float(br@sol.x) if br is not None else 0.)
  r['hand_motion']=b['motion_records'];r['board_motion']=board_motion;results.append(r)
 return results
