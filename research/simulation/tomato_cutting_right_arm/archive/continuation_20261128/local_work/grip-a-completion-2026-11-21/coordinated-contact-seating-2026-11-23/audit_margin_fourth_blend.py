from higher_margin_force_allocation_v2 import *
from fast_extended_contact_target import fast_checked
from scipy.spatial.transform import Rotation
from clearance_cache import ClearanceCache
base=json.loads((P/'plateau_v9_sampled_route.json').read_text())['samples'];rows=[];checker=ClearanceCache()
def bump(t,a,b,c,d):return min(float(np.clip((t-a)/(b-a),0,1)),float(np.clip((d-t)/(d-c),0,1)))
for i in range(374,411):
 node=base[i];angles=[('y',bump(i,374,382,384,391)),('z',.25*bump(i,382,389,399,410))];R=np.array(node['candidate']['hand_rotation_in_knife'])
 for axis,angle in angles:R=Rotation.from_euler(axis,angle,degrees=True).as_matrix()@R
 c=dict(node['candidate'],hand_rotation_in_knife=R.tolist());g=fast_checked(c,node['geometry']['audit']['arm_q']);a=solve(g['candidate'],node['allocation']['part_normal_N']) if g['passed'] else None;l=checker.check(g['candidate'],np.array(g['candidate']['joint_rad'])+a['preload_rad']) if a and a['feasible'] else None;r=dict(index=i,candidate=g['candidate'],geometry=g,allocation=a,loaded=l,angles_deg=angles,passed=bool(g['passed'] and a and a['feasible'] and l and l['passed']));rows.append(r);print(i,r['passed'],flush=True)
(P/'margin_fourth_blend_audit.json').write_text(json.dumps(dict(samples=rows,passed=all(x['passed'] for x in rows),scope='Offline smooth fourth-region wrist blend, higher support targets, same physical limits'),indent=2))
