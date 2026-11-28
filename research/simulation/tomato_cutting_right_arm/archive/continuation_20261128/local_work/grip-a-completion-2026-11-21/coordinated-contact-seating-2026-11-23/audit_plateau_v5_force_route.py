from friction_board_force_schedule import *
from polish_contacts_extended import polish
from scipy.spatial.transform import Rotation
source=json.loads((P/'plateau_v3_force_route_audit.json').read_text());rows=[];desired=[0,2.4,1.4,1.3,.55,0]
def bump(t,a,b,c,d):return min(float(np.clip((t-a)/(b-a),0,1)),float(np.clip((d-t)/(d-c),0,1)))
for i,node in enumerate(source['samples']):
 t=0 if i==0 else node['index']-1+node['fraction'];by=.1*bump(t,94.75,95.5,96.5,97.25)-.1*bump(t,101,101.25,101.75,102)+.1*bump(t,105.25,105.75,105.75,106.25);c=dict(node['candidate'])
 if by:c['hand_rotation_in_knife']=(Rotation.from_euler('y',by,degrees=True).as_matrix()@np.array(c['hand_rotation_in_knife'])).tolist();c,_=polish(c)
 try:r=solve(c,desired)
 except ValueError as e:r=dict(feasible=False,reason=str(e))
 if r['feasible']:desired=r['part_normal_N']
 rows.append(dict(source_sample=i,index=node['index'],fraction=node['fraction'],hand_y_adjustment_deg=by,candidate=c,allocation=r));print(i,r['feasible'],flush=True)
(P/'plateau_v5_force_route_audit.json').write_text(json.dumps(dict(samples=rows,passed=all(x['allocation']['feasible'] for x in rows),scope='Offline force screening, localized wrist-Y transitions; full checks pending'),indent=2))
