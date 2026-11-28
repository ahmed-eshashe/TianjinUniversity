"""Isolated force-based compliant material validation; never opens project stage."""
from pathlib import Path
import json,time,traceback
W=Path(__file__).resolve().parent;out=W/'reports/fixture01';out.mkdir(exist_ok=False)
app=None;start=time.monotonic();rows=[]
try:
 from isaaclab.app import AppLauncher
 app=AppLauncher(headless=True,enable_cameras=False,device='cpu',visualizer=['none']).app
 import numpy as np,torch
 from pxr import UsdGeom,UsdPhysics,UsdShade,PhysxSchema,Gf
 import isaaclab.sim as su
 from isaaclab_physx.physics import PhysxCfg,PhysxManager
 from isaaclab.assets import RigidObject,RigidObjectCfg
 from isaaclab.app.settings_manager import get_settings_manager
 dt=1/1920.;sim=su.SimulationContext(su.SimulationCfg(device='cpu',dt=dt,gravity=(0,0,-9.81),use_fabric=False,use_newton_actuators=False,physics=PhysxCfg(solver_type=0,max_velocity_iteration_count=4),log_dir=str(out)))
 def material(path,k):
  m=UsdShade.Material.Define(sim.stage,path);api=UsdPhysics.MaterialAPI.Apply(m.GetPrim());api.CreateStaticFrictionAttr(.8);api.CreateDynamicFrictionAttr(.6);api.CreateRestitutionAttr(0.)
  pa=PhysxSchema.PhysxMaterialAPI.Apply(m.GetPrim());pa.CreateFrictionCombineModeAttr('average');pa.CreateRestitutionCombineModeAttr('average')
  if k:pa.CreateCompliantContactStiffnessAttr(k);pa.CreateCompliantContactDampingAttr(10.);pa.CreateCompliantContactAccelerationSpringAttr(False)
  return m
 rigidmat=material('/Materials/Rigid',0)
 def cube(path,size,pos,mat,dynamic=False):
  c=UsdGeom.Cube.Define(sim.stage,path);c.CreateSizeAttr(1.);c.AddTranslateOp().Set(Gf.Vec3d(*pos));c.AddScaleOp().Set(Gf.Vec3d(*size));p=c.GetPrim();UsdPhysics.CollisionAPI.Apply(p);api=PhysxSchema.PhysxCollisionAPI.Apply(p);api.CreateRestOffsetAttr(0.);api.CreateContactOffsetAttr(.002)
  UsdShade.MaterialBindingAPI.Apply(p).Bind(mat,materialPurpose='physics')
  if dynamic:
   UsdPhysics.RigidBodyAPI.Apply(p);UsdPhysics.MassAPI.Apply(p).CreateMassAttr(.2);PhysxSchema.PhysxContactReportAPI.Apply(p).CreateThresholdAttr(0.);r=PhysxSchema.PhysxRigidBodyAPI.Apply(p);r.CreateSolverPositionIterationCountAttr(64);r.CreateSolverVelocityIterationCountAttr(4);r.CreateLinearDampingAttr(0.);r.CreateAngularDampingAttr(0.)
 cube('/Ground',(.6,.2,.02),(0,0,-.01),rigidmat)
 blocks=[];ks=[0.,10000.,20000.,40000.];poses=[]
 for i,k in enumerate(ks):
  pos=(-.15+.1*i,0,.006);path='/Block'+str(i);cube(path,(.04,.04,.01),pos,material('/Materials/M'+str(i),k),True);blocks.append(RigidObject(RigidObjectCfg(prim_path=path,spawn=None,init_state=RigidObjectCfg.InitialStateCfg(pos=pos,rot=(0,0,0,1)))));poses.append([*pos,0,0,0,1])
 sim.reset();get_settings_manager().set_bool('/physics/disableContactProcessing',False)
 view=PhysxManager.get_physics_sim_view().create_rigid_contact_view(['/Block'+str(i) for i in range(4)],[['/Ground'] for _ in range(4)],max_contact_data_count=128)
 def arr(a):return a.numpy() if hasattr(a,'numpy') else np.asarray(a)
 def set_force(force):
  for b in blocks:b.set_external_force_and_torque(torch.tensor([[force]],dtype=torch.float32),torch.zeros((1,1,3)),is_global=True)
 def reset():
  set_force((0,0,0))
  for b,p in zip(blocks,poses):b.write_root_pose_to_sim_index(root_pose=torch.tensor([p],dtype=torch.float32));b.write_root_velocity_to_sim_index(root_velocity=torch.zeros((1,6)));b.update(dt)
 def run(label,seconds,force=(0.,0.,0.)):
  set_force(force)
  for j in range(round(seconds/dt)):
   for b in blocks:b.write_data_to_sim()
   sim.step(render=False)
   for b in blocks:b.update(dt)
   if j%8==0 or j==round(seconds/dt)-1:
    fp,cp,n,seps,count,starts=[arr(x) for x in view.get_contact_data(dt=dt)];fm=arr(view.get_contact_force_matrix(dt=dt));entry=[]
    for i,b in enumerate(blocks):
     p=b.data.root_pose_w.torch[0].numpy();vel=b.data.root_vel_w.torch[0].numpy();ids=slice(int(starts[i,0]),int(starts[i,0]+count[i,0]));entry.append(dict(k=ks[i],pose=p.tolist(),velocity=vel.tolist(),force=fm[i,0].tolist(),count=int(count[i,0]),separations=seps[ids].reshape(-1).tolist(),point_forces=fp[ids].reshape(-1).tolist(),normals=n[ids].tolist()))
     assert np.isfinite(p).all() and np.isfinite(vel).all()
    rows.append(dict(phase=label,t=(j+1)*dt,blocks=entry))
  (out/'progress.json').write_text(json.dumps({'phase':label,'wall_s':time.monotonic()-start}));print(label,flush=True)
 reset();run('settle',1.)
 run('release',.15,(0.,0.,4.))
 reset();run('settle_stick',.8);run('subthreshold_slide',.5,(.5,0.,0.))
 reset();run('settle_slip',.8);run('superthreshold_slide',.15,(2.,0.,0.))
 (out/'measurements.json').write_text(json.dumps(rows))
 result={'wall_s':time.monotonic()-start,'dt':dt,'mass_kg':.2,'friction':[.8,.6],'damping_N_s_m':10,'force_based':True,'blocks':[]}
 for i,k in enumerate(ks):
  static=[r['blocks'][i] for r in rows if r['phase']=='settle' and r['t']>.8];release=[r['blocks'][i] for r in rows if r['phase']=='release' and r['blocks'][i]['pose'][2]>.008];s0=[r['blocks'][i] for r in rows if r['phase']=='settle_stick'][-1];s1=[r['blocks'][i] for r in rows if r['phase']=='subthreshold_slide'][-1];t0=[r['blocks'][i] for r in rows if r['phase']=='settle_slip'][-1];t1=[r['blocks'][i] for r in rows if r['phase']=='superthreshold_slide'][-1]
  f=float(np.mean([np.linalg.norm(r['force']) for r in static]));geom=float(np.mean([.005-r['pose'][2] for r in static]));pred=float(np.mean([k*sum(max(0,-v) for v in r['separations']) for r in static]));rf=max([np.linalg.norm(r['force']) for r in release],default=float('inf'));stick=abs(s1['pose'][0]-s0['pose'][0]);slip=abs(t1['pose'][0]-t0['pose'][0]);count=np.mean([r['count'] for r in static]);compression=max([max([max(0,-s) for s in r['separations']],default=0.) for r in static]);spring_error=abs(pred-f)/f if k else None
  checks={'weight_force_error_under_5pct':abs(f-1.962)/1.962<.05,'compression_under_0_5mm':compression<=.0005,'separated_contact_force_under_0_01N':rf<.01,'subthreshold_drift_under_0_1mm':stick<.0001,'superthreshold_slide_over_1mm':slip>.001,'spring_point_sum_error_under_5pct':spring_error is None or spring_error<.05}
  result['blocks'].append(dict(k=k,normal_force_N=f,geometric_compression_m=geom,reported_max_compression_m=compression,contact_count=count,spring_predicted_force_N=pred,spring_relative_error=spring_error,separated_max_force_N=float(rf),stick_drift_m=stick,slip_displacement_m=slip,checks=checks,pass_all=all(checks.values())))
 result['pass_all']=all(x['pass_all'] for x in result['blocks']);(out/'result.json').write_text(json.dumps(result,indent=2));print(json.dumps(result),flush=True)
except Exception:
 (out/'failure.txt').write_text(traceback.format_exc());traceback.print_exc()
finally:
 if app:app.close()
