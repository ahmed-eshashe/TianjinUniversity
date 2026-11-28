from higher_margin_force_allocation_v2 import *
from fast_extended_contact_target import fast_checked
from scipy.spatial.transform import Rotation
from clearance_cache import ClearanceCache
src=json.loads((P/'plateau_v9_sampled_route.json').read_text())['samples'];prior=json.loads((P/'higher_margin_route_audit.json').read_text())['samples'];rows=[];checker=ClearanceCache()
def bump(t,a,b,c,d):return min(float(np.clip((t-a)/(b-a),0,1)),float(np.clip((d-t)/(d-c),0,1)))
for i,node in enumerate(src):
 angles=[('z',-1.25*bump(i,20,28,55,65)),('z',.5*bump(i,65,77,90,100)),('y',-.5*bump(i,315,325,357,367)),('z',.25*bump(i,374,382,399,410))];R=np.array(node['candidate']['hand_rotation_in_knife']);changed=any(a for _,a in angles)
 if changed:
  for axis,angle in angles:R=Rotation.from_euler(axis,angle,degrees=True).as_matrix()@R
  c=dict(node['candidate'],hand_rotation_in_knife=R.tolist());g=fast_checked(c,node['geometry']['audit']['arm_q']);c=g['candidate'];a=solve(c,node['allocation']['part_normal_N']) if g['passed'] else None;l=checker.check(c,np.array(c['joint_rad'])+a['preload_rad']) if a and a['feasible'] else None;passed=bool(g['passed'] and a and a['feasible'] and l and l['passed'])
 else:c=node['candidate'];g=node['geometry'];a=prior[i]['allocation'];l=prior[i]['loaded'];passed=prior[i]['passed']
 row=dict(index=i,candidate=c,geometry=g,allocation=a,loaded=l,angles_deg=angles,changed=changed,passed=passed);rows.append(row)
 if changed or i%50==0:print(i,passed,flush=True)
 if i%20==0:(P/'margin_route_v2_partial.json').write_text(json.dumps(dict(samples=rows),indent=2))
(P/'margin_route_v2_audit.json').write_text(json.dumps(dict(samples=rows,passed=all(x['passed'] for x in rows),scope='Offline wrist trajectory alternative with 0.6N four-finger minimum targets; original validation and caps retained; no native qualification'),indent=2))
