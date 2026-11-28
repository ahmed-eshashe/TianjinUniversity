from recruitment_screen import *
from fast_full_geometry import GeometryCache
from lowercurl_full_path_force_check import check
from scipy.optimize import least_squares
from itertools import product
src=json.loads((P/'lowercurl_full_path_preflight_v5.json').read_text())['samples'][-1];c0=src['candidate'];K=np.array(c0['cutting_pose']);R0=np.array(c0['hand_rotation_in_knife']);t0=np.array(c0['hand_root_in_knife_m']);q0=np.array(c0['joint_rad']);caps=caps.copy();caps[2:4]=1.43;g=GeometryCache();rows=[]
settings=list(product([0.,-.08,.08],[0.,-.08,.08],[0.,-.002,.002],[0.,.002,-.002]));settings.sort(key=lambda x:sum((v/s)**2 for v,s in zip(x,[.08,.08,.002,.002])))
for idx,(ry,rz,ty,tz) in enumerate(settings):
 R=Rotation.from_rotvec([0,ry,rz]).as_matrix()@R0;t=t0+np.array([0,ty,tz]);yaw=.94
 def unpack(z):return np.r_[yaw,z]
 def fun(z):return np.array([1000*(digit_gap(R,t,unpack(z),d)[0]-.00005) for d in ['thumb','index','middle','ring','pinky']])
 fit=least_squares(fun,np.clip(q0[1:],1e-6,caps[1:]-1e-6),bounds=(np.zeros(5)+1e-6,caps[1:]-1e-6),max_nfev=40,diff_step=1e-4);q=unpack(fit.x);row=dict(index=idx,perturbation=[ry,rz,ty,tz],passed=False,contact_error_mm=float(max(abs(fun(fit.x)))))
 if row['contact_error_mm']<.05:
  X=np.eye(4);X[:3,:3]=R;X[:3,3]=t;H=K@X;arm,pe,re=m.hand.kin.solve(H[:3,3]+H[:3,:3]@np.array([0,0,.065]),H[:3,:3],np.array(c0['arm_q']));c=dict(joint_rad=q.tolist(),arm_q=arm.tolist(),hand_rotation_in_knife=R.tolist(),hand_root_in_knife_m=t.tolist(),cutting_pose=K.tolist());f=check(c)[0];a=g.check(arm,q,K);loaded=g.check(arm,np.array(f['command']),K) if f['feasible'] else None;gap=m.audit(R,t,q)['right_rh_hand_base_link']['handle']['distance_m'];ok=bool(pe<.0003 and re<.003 and abs(arm[5])<=.9 and arm[1]<=1.9 and gap<.007 and f['feasible'] and f['opposition']<-.5 and a['passed'] and loaded and loaded['board_gap_m']>.003 and loaded['blade_gap_m']>.002 and not loaded['self_intersections'] and not loaded['knife_nonhand_intersections']);row.update(passed=ok,candidate=c,force=f,geometry=a,loaded=loaded,palm_gap_m=gap)
 rows.append(row);(P/'lowercurl_nearpalm055_local_search.json').write_text(json.dumps(dict(samples=rows,passed=any(x['passed'] for x in rows),scope='Static local screening only; connected path and native validation required'),indent=2));print('LOCAL_SEARCH',idx,row['passed'],row['contact_error_mm'],row.get('force',{}).get('opposition'),flush=True)
 if row['passed']:break
