"""Read-only instantaneous native friction and normal-force diagnostics."""
import numpy as np

def snapshot(view,bodies,filters,hands,kb,ki,scene,dt,arr):
 try:
  forces,points,count,starts=[np.array(arr(v),copy=True) for v in view.get_friction_data(dt=dt)]
  normal,normal_points,normals,separations,ncount,nstarts=[np.array(arr(v),copy=True) for v in view.get_contact_data(dt=dt)]
  pairs=[(i,ki) for i in hands]+[(kb,filters.index(scene[p])) for p in ['board_path','counter_path']];rows=[]
  for i,j in pairs:
   if not count[i,j] and not ncount[i,j]:continue
   a,b=int(starts[i,j]),int(starts[i,j]+count[i,j]);na,nb=int(nstarts[i,j]),int(nstarts[i,j]+ncount[i,j]);rows.append(dict(sensor=bodies[i],filter=filters[j],friction_forces_N=forces[a:b].tolist(),friction_points_m=points[a:b].tolist(),normal_force_sum_N=float(normal[na:nb].sum()),normal_vector_sum_N=(normal[na:nb]*normals[na:nb]).sum(0).tolist(),friction_vector_sum_N=forces[a:b].sum(0).tolist()))
  return dict(available=True,scope='Instantaneous sensor/filter forces; not control-window averages. No physics settings changed.',pairs=rows)
 except Exception as e:return dict(available=False,error=repr(e),scope='Read-only optional telemetry failure; controller unchanged')
