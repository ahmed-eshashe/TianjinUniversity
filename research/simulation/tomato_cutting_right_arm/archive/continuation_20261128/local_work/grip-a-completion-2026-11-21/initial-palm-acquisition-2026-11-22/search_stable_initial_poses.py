"""Offline endpoint search only. No scene writes, controller changes or simulation."""
import json, sys, numpy as np
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation
from pxr import UsdGeom
from cooked_model import Model,R,W,overlap_radius,convex_distance
old=R.parent/'supported-palm-approach-2026-11-22'
text=(R/'audit_grounded_endpoint.py').read_text();prefix=text.split(";p=json.loads((R/'grounded_palm_target_screen.json')")[0];ns={};exec(compile(prefix,'geometry_extractor','exec'),ns);m=ns['m'];extract=ns['ns']['full_robot_self_check']
d=json.loads((old/'grounded_palm_target_screen.json').read_text());candidate=d['candidate'];family=int(sys.argv[1]) if len(sys.argv)>1 else None
if family is not None:
 candidate=next(x['candidate'] for x in json.loads((R/'alternative_grasp_families.json').read_text()) if x['hand_roll_about_handle_deg']==family and x['geometry_passed'])
output_name='initial_pose_search.json' if family is None else f'family_{family}_stable_search.json'
ref=next(x for x in d['cases'] if x['roll_from_actual_rest_deg']==60);q=np.array(candidate['joint_rad']);geom,filtered=extract(m.stage,m.hand,ref['arm_q'],q);H=m.hand.kin.transforms(ref['arm_q'])[m.hand.kin.hand_path];rigid=[]
for name,v,_ in geom:
 if '/right_rh_' in name or name.endswith('W4C4A2_link7'):
  rigid.append((name,(v-H[:3,3])@H[:3,:3]))
config=json.loads((W/'scene_config.json').read_text());xc=UsdGeom.XformCache();meshes={}
for label in ['board_path','counter_path']:
 p=m.stage.GetPrimAtPath(config[label]);mesh=UsdGeom.Mesh(p);T=np.array(xc.GetLocalToWorldTransform(p)).T;v=np.array(mesh.GetPointsAttr().Get());v=v@T[:3,:3].T+T[:3,3];counts=list(mesh.GetFaceVertexCountsAttr().Get());idx=list(mesh.GetFaceVertexIndicesAttr().Get());offset=0;tri=[]
 for count in counts:
  face=idx[offset:offset+count];offset+=count
  for j in range(1,count-1):tri.append(v[[face[0],face[j],face[j+1]]])
 tri=np.array(tri);meshes[label]=(tri,tri.min(1),tri.max(1))
def clip(poly,eq):
 for plane in eq:
  if len(poly)==0:return poly
  result=[]
  for a,b in zip(poly,np.roll(poly,-1,axis=0)):
   da=a@plane[:3]+plane[3];db=b@plane[:3]+plane[3];ia=da<=1e-10;ib=db<=1e-10
   if ia!=ib:result.append(a+da/(da-db)*(b-a))
   if ib:result.append(b)
  poly=np.array(result)
 return poly

def collisions(geometries,first=True):
 hits=[]
 for name,v in geometries:
  lo=v.min(0);hi=v.max(0);eq=None
  for label,(tri,tlo,thi) in meshes.items():
   ids=np.flatnonzero(np.all(thi>=lo,axis=1)&np.all(tlo<=hi,axis=1))
   if len(ids) and eq is None:eq=ConvexHull(v).equations
   for i in ids:
    poly=clip(tri[i],eq)
    if len(poly)>=3 and -max(eq[:,:3]@poly.mean(0)+eq[:,3])>1e-6:
     hits.append([name,label,int(i)])
     if first:return hits
     break
 return hits

if __name__=='__main__':
 rr=np.array(candidate['hand_rotation_in_knife']);tt=np.array(candidate['hand_root_in_knife_m']);kv=np.concatenate(m.handle+m.blade);pivot=np.concatenate(m.handle).mean(0);Kref=np.array(ref['knife_world']);board=np.array(config['board_world_bounds']);cases=[];survivors=[];stats={};seed=np.array(ref['arm_q']);counter=0
 print('knife bounds',kv.min(0),kv.max(0),'COM',m.com,'handlepivot',pivot,flush=True)
 # Include front-edge overhang, without moving the board or counter.
 from wrench_model import build,CAPS,STIFF
 from scipy.optimize import linprog
 b=build(m,dict(candidate,cutting_pose=Kref.tolist()));A,T,G,P,qq=[b[k] for k in ['A','T','G','P','q']];jn=['right_rh_thumb_cmc_yaw','right_rh_thumb_cmc_pitch']+['right_rh_'+f+'_mcp_pitch' for f in ['index','middle','ring','pinky']];lim=np.array([m.hand.kin.limits[n] for n in jn]);hi=np.minimum(CAPS,STIFF*(lim[:,1]-qq));lo=np.maximum(-CAPS,STIFF*(lim[:,0]-qq))
 for stable in json.loads((R/'stable_rest_orientations.json').read_text())['orientations']:
  roll=stable['index'];sr=np.array(stable['rotation']);g=sr.T@np.array([0,0,-m.mass*9.81]);lp=linprog(np.ones(A.shape[1]),A_eq=A,b_eq=-np.r_[g,[0,0,0]],A_ub=np.r_[T,-T,P@G,-P@G],b_ub=np.r_[hi,-lo,[4,8,4,4,4,4],[-.3,-.3,-.3,-.3,-.3,0]],bounds=(0,None),method='highs')
  if not lp.success:
   print('force reject stable orientation',roll,flush=True);continue
  for yaw in range(0,360,30):
   rot=Rotation.from_euler('z',yaw,degrees=True).as_matrix()@sr;rv=kv@rot.T
   for x,y in [(x,y) for y in [-1.16,-1.10,-1.02,-.94,-.82,-.7,-.6] for x in [-.22,-.1,.02]]:
    trans=np.array([x,y,0.])-rot@pivot;trans[2]=board[1,2]-rv[:,2].min();v=rv+trans
    low=v[v[:,2]<board[1,2]+.0002]
    # Require real board footprint under all lowest knife vertices, with 1 mm XY margin.
    if not np.all((low[:,:2]>board[0,:2]+.001)&(low[:,:2]<board[1,:2]-.001)):continue
    hr=rot@rr;hp=rot@tt+trans;world=[(n,a@hr.T+hp) for n,a in rigid];counter+=1
    hits=collisions(world)
    if hits:stats['fixed_wrist_or_hand_collision']=stats.get('fixed_wrist_or_hand_collision',0)+1;continue
    arm,pe,re=m.hand.kin.solve(hp+hr@np.array([0,0,.065]),hr,seed)
    row=dict(stable_orientation_index=roll,yaw_deg=yaw,handle_xy=[x,y],knife_world=np.block([[rot,trans[:,None]],[np.zeros((1,3)),np.ones((1,1))]]).tolist(),arm_q=arm.tolist(),position_error_m=pe,rotation_error_rad=re)
    cases.append(row)
    if not(pe<.0002 and re<.002 and abs(arm[5])<=.9 and arm[1]<=1.9):stats['ik_or_corridor']=stats.get('ik_or_corridor',0)+1;continue
    full,filtered=extract(m.stage,m.hand,arm,q);hits=collisions([(n,a) for n,a,_ in full if '/right_rh_' in n or '/right_AR5_' in n]);row['environment_hits']=hits
    if hits:stats['full_arm_collision']=stats.get('full_arm_collision',0)+1;continue
    bad=[]
    for i,(pa,a,_) in enumerate(full):
     for pb,b,_ in full[i+1:]:
      if pa==pb or frozenset((pa,pb)) in filtered:continue
      if overlap_radius(a,b)>1e-6:bad.append([pa,pb])
    row['self_hits']=bad
    knife=[a@rot.T+trans for a in m.handle+m.blade];row['knife_nonhand_hits']=[n for n,a,_ in full if '/right_rh_' not in n and max(overlap_radius(a,h) for h in knife)>1e-6]
    if bad or row['knife_nonhand_hits']:stats['self_or_knife_collision']=stats.get('self_or_knife_collision',0)+1;continue
    survivors.append(row);print('SURVIVOR',roll,yaw,x,y,flush=True)
   print('progress',roll,yaw,'board-supported',counter,'fixed-clear',len(cases),'survivors',len(survivors),flush=True)
   (R/output_name).write_text(json.dumps(dict(scope='Offline endpoints only; triangle surface intersection screening is not clearance/path/native certification.',candidate=candidate,tested_board_supported=counter,rejections=stats,fixed_wrist_clear_cases=cases,survivors=survivors,complete=False),indent=2))
 if not (R/output_name).exists():
  (R/output_name).write_text(json.dumps(dict(candidate=candidate,tested_board_supported=counter,rejections=stats,fixed_wrist_clear_cases=cases,survivors=survivors,complete=False)))
 data=json.loads((R/output_name).read_text());data['complete']=True;(R/output_name).write_text(json.dumps(data,indent=2));print('DONE',stats,flush=True)
