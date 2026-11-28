"""Offline search over wrist seating progress and knife roll timing. Never executable."""
from recruitment_screen import *
from scipy.optimize import least_squares
from scipy.spatial.transform import Slerp
from audit_connection_margin import check
sys.path.insert(0,str(D));from full_geometry import full_check
source=json.loads((P/'native_recruitment_10/recruitment_result.json').read_text());s=source['last'];K0=mat(s['knife_pose']);H0=mat(s['hand_pose']);X0=np.linalg.inv(K0)@H0;end=json.loads((P/'wrapped_seating_shift12.json').read_text())[0];t0=X0[:3,3];t1=np.array(end['hand_root_in_knife_m']);rs=Slerp([0,1],Rotation.from_matrix([X0[:3,:3],end['hand_rotation_in_knife']]));ks=Slerp([0,1],Rotation.from_matrix([K0[:3,:3],np.array(end['cutting_pose'])[:3,:3]]));q0=np.array(s['q'])[ids[7:]];parts=['thumb','index','middle','ring','pinky'];upper=np.array([m.hand.kin.limits[x][1] for x in ['right_rh_thumb_cmc_yaw','right_rh_thumb_cmc_pitch']+['right_rh_'+d+'_mcp_pitch' for d in parts[1:]]]);upper[1]=.315;upper[2:4]=1.43;verts=np.concatenate(m.handle+m.blade);rows=[]
for beta in np.linspace(0,.2,17):
 R=rs(beta).as_matrix();t=(1-beta)*t0+beta*t1
 def fun(z):return np.r_[[1000*(digit_gap(R,t,z,d)[0]-.00005) for d in parts],.001*(z-q0)]
 fit=least_squares(fun,np.clip(q0,1e-6,upper-1e-6),bounds=(np.zeros(6)+1e-6,upper-1e-6),max_nfev=80,diff_step=1e-4);q=fit.x;fit_ok=max(abs(fun(q)[:5]))<.05;w=m.world(R,t,q);q0=q;seed=np.array(s['q'])[ids[:7]]
 for alpha in np.linspace(0,.15,13):
  K=K0.copy();K[:3,:3]=ks(alpha).as_matrix();K[2,3]=board-min((verts@K[:3,:3].T)[:,2]);bg=min(float((v@K[:3,:3].T+K[:3,3])[:,2].min()-board) for vs in w.values() for v in vs);r=dict(alpha=float(alpha),beta=float(beta),board_gap_m=bg,fit_ok=bool(fit_ok),force_feasible=False,geometry_screen=False)
  if fit_ok and bg>.003:
   X=np.eye(4);X[:3,:3]=R;X[:3,3]=t;H=K@X;arm,pe,re=m.hand.kin.solve(H[:3,3]+H[:3,:3]@np.array([0,0,.065]),H[:3,:3],seed);seed=arm;ok=bool(pe<.0003 and re<.003 and abs(arm[5])<=.9 and arm[1]<=1.9)
   if ok:
    c=dict(joint_rad=q.tolist(),arm_q=arm.tolist(),hand_rotation_in_knife=R.tolist(),hand_root_in_knife_m=t.tolist(),cutting_pose=K.tolist());f=check(c)[0];r.update(force_feasible=f['feasible'],geometry_screen=True,candidate=c,force=f)
    if f['feasible']:
     geo=full_check(arm,q,K);loaded=full_check(arm,np.array(f['command']),K);r['full_geometry']=geo;r['loaded_geometry']=loaded;r['fully_screened']=bool(geo['passed'] and not loaded['self_intersections'] and not loaded['knife_nonhand_intersections'] and loaded['board_gap_m']>.003 and loaded['blade_gap_m']>.002)
  rows.append(r)
 (P/'roll_entry_fine_search.json').write_text(json.dumps(dict(executable=False,samples=rows),indent=2));print('beta',beta,'feasiblealpha',[r['alpha'] for r in rows if r['beta']==beta and r.get('fully_screened',False)],flush=True)
