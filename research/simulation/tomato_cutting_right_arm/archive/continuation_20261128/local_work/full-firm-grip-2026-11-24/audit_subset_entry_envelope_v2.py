from recruitment_screen import *
from fast_full_geometry import GeometryCache
from wrench_model import CAPS,STIFF
from itertools import product
r=json.loads((P/'native_subset_acquisition_01/subset_recruitment_result.json').read_text());s=r['last'];plan=json.loads((P/'subset_entry_v2_preflight.json').read_text());nodes=plan['samples'];contact=np.array(nodes[0]['contact_q']);hand=np.array(s['target_q'])[ids[7:]];bias=hand-contact;planned=np.array([np.array(n['force']['command'])-np.array(n['contact_q']) for n in nodes]);upper=np.minimum(np.minimum(CAPS/STIFF,caps-np.max(np.array([n['contact_q'] for n in nodes]),axis=0)),np.maximum(bias,planned.max(0))+.01);upper[4]=0;bias[4]=0;contact[4]=hand[4];assert np.all(bias>=-1e-8) and np.all(bias<=upper+1e-8);g=GeometryCache();rows=[]
for bits in product([0.,1.],repeat=5):
 z=contact.copy();z[[0,1,2,3,5]]+=np.array(bits)*upper[[0,1,2,3,5]];a=g.check(np.array(s['target_q'])[ids[:7]],z,mat(s['knife_pose']));ok=not a['self_intersections'] and not a['knife_nonhand_intersections'] and a['board_gap_m']>.003 and a['blade_gap_m']>.002;rows.append(dict(passed=bool(ok),geometry=a))
u=0;angles=[]
for _ in range(201):
 u=min(1.,float(np.interp(np.interp(u,[n['path_fraction'] for n in nodes],[n['degrees'] for n in nodes])+.005,[n['degrees'] for n in nodes],[n['path_fraction'] for n in nodes])));angles.append(float(np.interp(u,[n['path_fraction'] for n in nodes],[n['degrees'] for n in nodes])))
rate=bool(np.max(np.diff([0]+angles))<=.005+1e-12);report=dict(passed=all(x['passed'] for x in rows) and rate,envelope=rows,authored_roll_rate_max_deg_s=float(np.max(np.diff([0]+angles))/.05),initial_bias=bias.tolist(),upper_bias=upper.tolist(),scope='Initial command envelope and authored rate; no native qualification');(P/'subset_entry_v2_envelope.json').write_text(json.dumps(report,indent=2));print(report['passed'])
