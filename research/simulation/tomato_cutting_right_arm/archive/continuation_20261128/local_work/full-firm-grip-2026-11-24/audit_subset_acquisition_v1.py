from recruitment_screen import *
from copy import deepcopy
from itertools import product
from plan_pinky_placement_v1 import plan as placement_plan
from plan_subset_recruitment_v1 import plan as recruitment_plan
from fast_full_geometry import GeometryCache
source=P/'native_recruitment_13';initial=json.loads((source/'open_reach_result.json').read_text())['last'];placement=placement_plan(initial,ids);(P/'pinky_placement_v1_preflight.json').write_text(json.dumps(placement,indent=2));assert placement['passed'];s=deepcopy(json.loads((source/'delayed_closure_result.json').read_text())['last']);opened=np.array(placement['initial_hand_q']);
for key in ['q','target_q']:
 for j in [3,4]:s[key][ids[7+j]]=float(opened[j])
planning=deepcopy(s);planning['target_q'][ids[7]]=1.24;ceiling=np.array(placement['contact_hand_q'])[4:]+np.array([0.,.04]);r=recruitment_plan(planning,ids,ceiling);assert r['passed'];g=GeometryCache();arm=np.array(s['q'])[ids[:7]];K=mat(s['knife_pose']);q=np.array(s['target_q'])[ids[7:]];checks=[]
commands=[]
for yaw in np.linspace(q[0],1.24,31):z=q.copy();z[0]=yaw;commands.append(('unloaded_yaw',z))
a=np.array(r['initial_hand_q']);b=np.array(r['ceiling_hand_q'])
for u in np.linspace(0,1,101):commands.append(('closure_and_preload',a+u*(b-a)))
for bits in product([0.,1.],repeat=3):
 z=a.copy()
 for j,t in zip([1,2,5],bits):z[j]=a[j]+t*(b[j]-a[j])
 commands.append(('independent_preload_corner',z))
for phase,z in commands:
 c=g.check(arm,z,K);ok=bool(np.all(z>=0) and np.all(z<=caps) and not c['self_intersections'] and not c['knife_nonhand_intersections'] and c['board_gap_m']>.003 and c['blade_gap_m']>.002 and abs(z[3]-opened[3])<1e-12 and abs(z[4]-opened[4])<1e-12);checks.append(dict(phase=phase,passed=ok,geometry=c,hand_q=z.tolist()))
report=dict(passed=placement['passed'] and r['passed'] and all(x['passed'] for x in checks),recruitment_plan=r,command_checks=checks,synthetic_geometry_start=s,scope='Offline geometry only. Existing recorded wrist pose with unacquired middle/ring modeled open; not a native achieved state. Requires fresh open-hand native run. All original force/speed/contact-loss/joint/clearance limits retained.')
(P/'subset_acquisition_v1_preflight.json').write_text(json.dumps(report,indent=2));print('SUBSET_ACQUISITION_PREFLIGHT',report['passed'],len(checks))
