from pathlib import Path
ns={'__file__':str(Path('finalize_grasp_candidate.py').resolve())};exec(Path('finalize_grasp_candidate.py').read_text().split('candidates=[]')[0],ns)
globals().update({k:v for k,v in ns.items() if k!='__file__'})
from scipy.optimize import least_squares
import time
p=W/'datasets/tripod_teacher01/train_medium_face180_00';sample=json.loads((p/'balanced_before_lift.json').read_text());names=json.loads((p/'joint_names.json').read_text())['all'];hn=['right_rh_thumb_cmc_yaw','right_rh_thumb_cmc_pitch',*[f'right_rh_{f}_mcp_pitch' for f in ['index','middle','ring','pinky']]];qa0=np.array([sample['q'][names.index(n)] for n in m.kin.names]);qh0=np.array([sample['q'][names.index(n)] for n in hn]);anchors=[]
def mat(p):
 a=np.eye(4);a[:3,:3]=Rotation.from_quat(p[3:]).as_matrix();a[:3,3]=p[:3];return a
K=mat(sample['knife_pose']);H0=mat(sample['hand_pose'])
for part in ['thumb','index','middle']:
 cs=[x for x in sample['contacts'] if x['part']==part];f=[x['force_N'] for x in cs];pt=np.average([x['point'] for x in cs],axis=0,weights=f);n=np.average([x['normal'] for x in cs],axis=0,weights=f);n/=np.linalg.norm(n);body='right_rh_'+part+'_distal';B=H0@m.transforms(qh0)[body];anchors.append(dict(body=body,point=B[:3,:3].T@(pt-B[:3,3]),normal=B[:3,:3].T@n))
lo=np.r_[m.kin.lower,[m.kin.limits[n][0]+.003 for n in hn],[-.160,-.166,-.150]];hi=np.r_[m.kin.upper,[min(m.kin.limits[n][1]-.003,v) for n,v in zip(hn,[1.2,.31,1.55,1.55,1.58,1.58])],[-.140,-.147,-.125]]
def face(x,z,sign):
 p=np.array([x,0,z]);n=np.array([0,sign,0]);dots=hh.equations[:,:3]@n;idx=np.flatnonzero(dots>1e-6);ds=-(hh.equations[:,:3]@p+hh.equations[:,3]);j=idx[np.argmin(ds[idx]/dots[idx])];return p+n*(ds[j]/dots[j]),hh.equations[j,:3]
def state(z,zheight):
 pos,rot=m.kin.pose(z[:7]);H=np.eye(4);H[:3,:3]=rot;H[:3,3]=pos-rot@PALM_OFFSET;T=m.transforms(z[7:13]);ae=[];ne=[];pg=[];targets=[]
 for i,a in enumerate(anchors):
  point,normal=face(z[13+i],zheight,1 if i==0 else -1);B=np.linalg.inv(K)@H@T[a['body']];ae.extend(B[:3,:3]@a['point']+B[:3,3]-point);ne.extend(B[:3,:3]@a['normal']-normal);vk=m.meshes[a['body']][0]@B[:3,:3].T+B[:3,3];pg.append(((vk-point)@normal).min());targets.append(dict(point=point.tolist(),normal=normal.tolist()))
 pre=z[7:13].copy();pre[1]=max(.015,pre[1]-.015);pre[2:4]-=.075
 return H,np.array(ae),np.array(ne),np.array(pg),gaps(H,z[7:13]),gaps(H,pre),pre,targets
rows=[];start=time.monotonic()
for zheight in [.001,-.001]:
 z0=np.r_[qa0,qh0,[-.153,-.164,-.140]];z0[7]=1.08;z0=np.clip(z0,lo+1e-6,hi-1e-6)
 def fun(z):
  H,ae,ne,pg,gg,gp,pre,ts=state(z,zheight)
  return np.r_[ae*1500,ne*8,np.maximum(.0002-pg,0)*5000,np.maximum(.001-np.array([g['board'] for g in gg.values()]),0)*5000,np.maximum(.001-np.array([g['board'] for g in gp.values()]),0)*5000,np.maximum(.002-np.array([g['blade'] for g in gg.values()]),0)*5000,np.maximum(.001-np.array([g['handle'] for g in gp.values()]),0)*4000,(z[11:13]-[1.5,1.57])*.2,(z[13:]-[-.153,-.164,-.140])*120,np.maximum(.003-(z[13]-z[14]),0)*4000,np.maximum(.008-(z[15]-z[13]),0)*4000,(z[:7]-qa0)*.01]
 sol=least_squares(fun,z0,bounds=(lo,hi),max_nfev=240,ftol=1e-8,xtol=1e-8,gtol=1e-7);H,ae,ne,pg,gg,gp,pre,ts=state(sol.x,zheight);routes=[];seed=sol.x[:7]
 for dz in [.045,0,.012,.08]:
  HH=H.copy();HH[2,3]+=dz;seed,pe,re=m.kin.solve(HH[:3,3]+HH[:3,:3]@PALM_OFFSET,HH[:3,:3],seed);routes.append(dict(dz=dz,pe=pe,re=re))
 row=dict(zheight=zheight,hand_target_world=H.tolist(),hand_in_knife=(np.linalg.inv(K)@H).tolist(),hand_from_knife=(np.linalg.inv(H)@K).tolist(),q=sol.x[:7].tolist(),hand_joint_rad=sol.x[7:13].tolist(),pre_hand_joint_rad=pre.tolist(),contact_errors_mm=(np.linalg.norm(ae.reshape(3,3),axis=1)*1000).tolist(),normal_errors=np.linalg.norm(ne.reshape(3,3),axis=1).tolist(),gaps=gg,pre_gaps=gp,targets=ts,routes=routes,nfev=sol.nfev,wall_s=time.monotonic()-start)
 row['pass_screen']=max(row['contact_errors_mm'])<1.5 and max(row['normal_errors'])<.25 and min(g['board'] for g in gg.values())>.0005 and min(g['board'] for g in gp.values())>.0005 and min(g['blade'] for g in gg.values())>.002 and min(g['handle'] for g in gp.values())>.0005 and all(r['pe']<.0003 and r['re']<.003 for r in routes)
 rows.append(row);(W/'reports/flat_sides_screen_v02.json').write_text(json.dumps(rows,indent=2));print(zheight,row['pass_screen'],row['contact_errors_mm'],row['normal_errors'],'board',min(g['board'] for g in gp.values()),'blade',min(g['blade'] for g in gg.values()),'wall',row['wall_s'],flush=True)
