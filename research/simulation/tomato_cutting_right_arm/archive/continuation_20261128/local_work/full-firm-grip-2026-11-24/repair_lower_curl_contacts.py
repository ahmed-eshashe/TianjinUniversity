from recruitment_screen import *
from scipy.optimize import brentq
from fast_full_geometry import GeometryCache
from palm_target_mu04_force_check import check
from copy import deepcopy
c=deepcopy(json.loads((P/'palm_endpoint_lower_curl_refinement.json').read_text())[0]);R=np.array(c['hand_rotation_in_knife']);t=np.array(c['hand_root_in_knife_m']);q=np.array(c['joint_rad']);upper=np.array([m.hand.kin.limits[n][1] for n in ['right_rh_thumb_cmc_yaw','right_rh_thumb_cmc_pitch']+['right_rh_'+d+'_mcp_pitch' for d in ['index','middle','ring','pinky']]]);upper[1]=.315;upper[2:4]=1.43;upper[4:]=np.minimum(upper[4:],1.55);roots=[]
for j,d in enumerate(['thumb','index','middle','ring','pinky'],1):
 original=q[j]
 def fun(v):
  z=q.copy();z[j]=v;return digit_gap(R,t,z,d)[0]-.00005
 candidates=[];xs=np.linspace(max(1e-6,original-.08),min(upper[j]-1e-6,original+.08),161);vals=[fun(x) for x in xs]
 for a,b,fa,fb in zip(xs[:-1],xs[1:],vals[:-1],vals[1:]):
  if fa*fb<=0:candidates.append(brentq(fun,a,b,xtol=1e-12))
 assert candidates,(d,'No root');q[j]=min(candidates,key=lambda x:abs(x-original));roots.append(dict(part=d,before_rad=original,after_rad=q[j],gap_error_m=fun(q[j])));print('CONTACT_ROOT',roots[-1],flush=True)
c['joint_rad']=q.tolist();K=np.array(c['cutting_pose']);arm=np.array(c['arm_q']);g=GeometryCache();geo=g.check(arm,q,K);r=dict(candidate=c,contact_repairs=roots,geometry=geo,passed=False,scope='Offline repaired lower-curl palm endpoint, not a native grasp or executable path')
try:
 f=check(c);loaded=[g.check(arm,np.array(x['command']),K) if x['feasible'] else None for x in f];r.update(force=f,loaded=loaded,passed=bool(geo['passed'] and all(x['feasible'] and x['opposition']<-.5 for x in f) and all(x and not x['self_intersections'] and not x['knife_nonhand_intersections'] and x['board_gap_m']>.003 and x['blade_gap_m']>.002 for x in loaded)))
except Exception as e:r['error']=repr(e)
(P/'palm_endpoint_lower_curl_repaired.json').write_text(json.dumps(r,indent=2));print('RESULT',r['passed'],[(x['on_board'],x['feasible']) for x in r.get('force',[])],r.get('error'),flush=True)
