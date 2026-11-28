"""Offline path-order search; not training and not an executable native plan."""
from recruitment_screen import *
from scipy.spatial.transform import Slerp
from fast_full_geometry import GeometryCache
from subset_entry_force_check_v2 import check as static_check
from motion_force_check_v1 import check as motion_check
from collections import deque
source=json.loads((P/'subset_measured_full_path_v2_preflight.json').read_text());assert source['passed'];base=source['samples'];betas=[0.,.005,.01,.025,.05,.075,.1,.15,.2,.25,.3,.35,.4,.45,.5,.55,.6,.645];angles=[0.,.25,.5,1.,2.,4.,8.,12.,16.,24.,32.,40.,48.384,56.,60.];K0=np.array(base[0]['candidate']['cutting_pose']);endK=np.array(json.loads((P/'lower_curl_yaw094_margin_audit.json').read_text())['candidate']['cutting_pose']);rs=Slerp([0,1],Rotation.from_matrix([K0[:3,:3],endK[:3,:3]]));total=Rotation.from_matrix(K0[:3,:3].T@endK[:3,:3]).magnitude();verts=np.concatenate(m.handle+m.blade);vertex=int(np.argmin((verts@rs(np.deg2rad(1.)/total).as_matrix().T)[:,2]));pivot=K0[:3,:3]@verts[vertex]+K0[:3,3];g=GeometryCache();nodes={};required=('thumb','index','middle','pinky')
for bi,beta in enumerate(betas):
 original=base[int(round(beta/.0025))]['candidate'];q=np.array(original['joint_rad']);X=np.eye(4);X[:3,:3]=original['hand_rotation_in_knife'];X[:3,3]=original['hand_root_in_knife_m']
 for ai,degrees in enumerate(angles):
  key=f'{bi},{ai}';record=dict(beta=beta,degrees=degrees,passed=False)
  try:
   K=K0.copy();K[:3,:3]=rs(np.deg2rad(degrees)/total).as_matrix();K[:3,3]=pivot-K[:3,:3]@verts[vertex]
   if ai:K[2,3]=board-min((verts@K[:3,:3].T)[:,2])
   H=K@X;seed=np.array(nodes.get(f'{bi-1},{ai}',{}).get('candidate',original)['arm_q']);arm,pe,re=m.hand.kin.solve(H[:3,3]+H[:3,:3]@np.array([0,0,.065]),H[:3,:3],seed);c=dict(original,arm_q=arm.tolist(),cutting_pose=K.tolist());force=static_check(c,required_parts=required)[0];geo=g.check(arm,q,K);loaded=g.check(arm,np.array(force['command']),K) if force['feasible'] else None;ok=bool(pe<.0003 and re<.003 and abs(arm[5])<=.9 and arm[1]<=1.9 and force['feasible'] and force['opposition']<-.5 and geo['passed'] and loaded and not loaded['self_intersections'] and not loaded['knife_nonhand_intersections'] and loaded['board_gap_m']>.003 and loaded['blade_gap_m']>.002);record.update(passed=ok,candidate=c,force=force,geometry=geo,loaded=loaded)
  except Exception as e:record['error']=repr(e)
  nodes[key]=record
 print('GRID_ROW',bi,beta,sum(nodes[f'{bi},{j}']['passed'] for j in range(len(angles))),flush=True)
(P/'motion_grid_v1_nodes.json').write_text(json.dumps(nodes,indent=2));queue=deque([(0,0)]);parents={(0,0):None};edges=[];goal=None
while queue:
 bi,ai=queue.popleft();a=nodes[f'{bi},{ai}']
 if bi==len(betas)-1:goal=(bi,ai);break
 for ni,nj in [(bi+1,ai),(bi,ai+1)]:
  if ni>=len(betas) or nj>=len(angles) or (ni,nj) in parents:continue
  b=nodes[f'{ni},{nj}']
  if not a['passed'] or not b['passed']:continue
  f=motion_check(dict(a['candidate'],motion_next=b['candidate']),required_parts=required)[0];edges.append(dict(source=[bi,ai],target=[ni,nj],feasible=f['feasible'],force=f))
  if f['feasible']:parents[ni,nj]=(bi,ai);queue.append((ni,nj))
path=[];point=goal
while point is not None:path.append(dict(index=list(point),node=nodes[f'{point[0]},{point[1]}']));point=parents[point]
path.reverse();report=dict(found=goal is not None,reachable=len(parents),maximum_reachable_beta=max(betas[i] for i,j in parents),valid_nodes=sum(x['passed'] for x in nodes.values()),edges=edges,path=path,scope='Coarse offline monotone ordering of relative palm approach and rigid-relative knife roll. Directed-friction hypothesis only. Requires dense geometry/motion checks, measured-start replanning and native validation; not training or qualification.');(P/'motion_grid_v1_report.json').write_text(json.dumps(report,indent=2));print('GRID_RESULT',report['found'],report['reachable'],report['maximum_reachable_beta'],flush=True)
