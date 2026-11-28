from higher_margin_force_allocation_v2 import *
from fast_extended_contact_target import fast_checked
from scipy.spatial.transform import Rotation
from clearance_cache import ClearanceCache
base=json.loads((P/'plateau_v9_sampled_route.json').read_text())['samples'];results=[]
def bump(t,a,b,c,d):return min(float(np.clip((t-a)/(b-a),0,1)),float(np.clip((d-t)/(d-c),0,1)))
for name,axis,amount,knots in [('second_y_minus_half','y',-.5,(65,77,90,100)),('fourth_y_plus_one','y',1.,(374,382,399,410))]:
 rows=[];checker=ClearanceCache()
 for i in range(knots[0],knots[-1]+1):
  node=base[i];angle=amount*bump(i,*knots);c=dict(node['candidate'],hand_rotation_in_knife=(Rotation.from_euler(axis,angle,degrees=True).as_matrix()@np.array(node['candidate']['hand_rotation_in_knife'])).tolist());g=fast_checked(c,node['geometry']['audit']['arm_q']);alloc=solve(g['candidate'],node['allocation']['part_normal_N']) if g['passed'] else None;l=checker.check(g['candidate'],np.array(g['candidate']['joint_rad'])+alloc['preload_rad']) if alloc and alloc['feasible'] else None;r=dict(index=i,geometry=g,candidate=g['candidate'],allocation=alloc,loaded=l,passed=bool(g['passed'] and alloc and alloc['feasible'] and l and l['passed']));rows.append(r);print(name,i,r['passed'],flush=True)
 result=dict(name=name,axis=axis,amount_deg=amount,knots=knots,samples=rows,passed=all(x['passed'] for x in rows));results.append(result);temp=P/'margin_smooth_regions_partial.tmp';temp.write_text(json.dumps(dict(samples=results),indent=2));temp.replace(P/'margin_smooth_regions_partial.json')
(P/'margin_smooth_regions_audit.json').write_text(json.dumps(dict(samples=results,passed=all(x['passed'] for x in results),scope='Offline continuous wrist-region alternatives with original caps and higher support targets'),indent=2))
