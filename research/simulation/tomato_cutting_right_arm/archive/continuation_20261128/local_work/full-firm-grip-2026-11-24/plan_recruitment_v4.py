from recruitment_screen import *
from itertools import product
def plan(state,actor_ids,ring_ceiling=None):
 K=mat(state['knife_pose']);H=mat(state['hand_pose']);rel=np.linalg.inv(K)@H;q=np.array(state['target_q'])[actor_ids[7:]];end=q.copy();contacts=[]
 for j,digit in [(1,'thumb'),(2,'index'),(3,'middle')]:
  lo=float(q[j]);found=False
  for hi in np.linspace(lo,caps[j],101)[1:]:
   z=q.copy();z[j]=hi
   if digit_gap(rel[:3,:3],rel[:3,3],z,digit)[0]<=.00005:
    for _ in range(18):
     mid=(lo+hi)/2;z[j]=mid
     if digit_gap(rel[:3,:3],rel[:3,3],z,digit)[0]>.00005:lo=mid
     else:hi=mid
    end[j]=(lo+hi)/2;z[j]=end[j];assert digit_gap(rel[:3,:3],rel[:3,3],z,digit)[1]=='right_rh_'+digit+'_distal';found=True;break
   lo=hi
  assert found,digit+' cannot reach'
  contacts.append(dict(digit=digit,angle_rad=float(end[j])))
 ceiling=end.copy();ceiling[1:4]=np.minimum(end[1:4]+np.array([.016,.016,.024]),caps[1:4]);
 if ring_ceiling is not None:ceiling[4:]=ring_ceiling
 rows=[]
 commands=[q+u*(ceiling-q) for u in np.linspace(0,1,101)]
 for bits in product([0.,1.],repeat=5):
  z=q.copy();z[1:]=q[1:]+np.array(bits)*(ceiling[1:]-q[1:]);commands.append(z)
 for i,z in enumerate(commands):
  u=i/(len(commands)-1);world=m.world(rel[:3,:3],rel[:3,3],z);bl=min(convex_distance(v,b)['distance_m'] for vs in world.values() for v in vs for b in m.blade);bg=min(float((v@K[:3,:3].T+K[:3,3])[:,2].min()-board) for vs in world.values() for v in vs);bad=[]
  for a,vs in world.items():
   if not any(d in a for d in ['thumb','index','middle']):continue
   digit=a.split('right_rh_')[1].split('_')[0]
   for b,bs in world.items():
    if digit in b or b=='right_rh_hand_base_link':continue
    if max(overlap_radius(v,w) for v in vs for w in bs)>1e-6:bad.append([a,b])
  rows.append(dict(u=float(u),board_gap_m=bg,blade_gap_m=bl,intersections=bad,passed=bool(bg>.003 and bl>.002 and not bad)))
 return dict(passed=all(x['passed'] for x in rows),initial_hand_q=q.tolist(),contact_hand_q=end.tolist(),ceiling_hand_q=ceiling.tolist(),contacts=contacts,samples=rows)
if __name__=='__main__':
 x=plan(state,ids);(P/'recruitment_preflight.json').write_text(json.dumps(x,indent=2));print(x['passed'],x['contacts'],flush=True)
