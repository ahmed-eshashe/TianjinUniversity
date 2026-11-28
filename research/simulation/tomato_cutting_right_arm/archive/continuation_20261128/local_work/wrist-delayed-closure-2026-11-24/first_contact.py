from screen import *
results=[]
for height in [.008,.010,.012,.016,.020]:
 H=H0.copy();H[2,3]+=height;rel=np.linalg.inv(K)@H;q=q0.copy()
 targets=[]
 for j,digit in [(4,'ring'),(5,'pinky')]:
  def gaps(angle):
   z=q0.copy();z[j]=angle;world=m.world(rel[:3,:3],rel[:3,3],z);items=[]
   for n,vs in world.items():
    if 'right_rh_'+digit+'_' not in n:continue
    d=min(convex_distance(v,h)['distance_m'] for v in vs for h in m.handle);ov=max(overlap_radius(v,h) for v in vs for h in m.handle);items.append((d-2*ov,n))
   return min(items)
  prev=.1;found=None
  for angle in np.arange(.12,1.501,.02):
   if gaps(angle)[0]<=.00005:
    lo=prev;hi=angle
    for _ in range(16):
     mid=(lo+hi)/2
     if gaps(mid)[0]>.00005:lo=mid
     else:hi=mid
    found=dict(digit=digit,angle_rad=float((lo+hi)/2),closest=gaps((lo+hi)/2));break
   prev=angle
  targets.append(found)
  if found:q[j]=found['angle_rad']
 x=check(H,q);results.append(dict(height_m=height,targets=targets,q=q.tolist(),endpoint=x));print(results[-1],flush=True)
(P/'first_contact_screen.json').write_text(json.dumps(results,indent=2))
