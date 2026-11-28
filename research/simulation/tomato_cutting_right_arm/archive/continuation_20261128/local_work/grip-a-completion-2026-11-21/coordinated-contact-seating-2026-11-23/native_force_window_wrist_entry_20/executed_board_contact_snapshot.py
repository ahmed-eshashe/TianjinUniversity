"""Read current native board contact data without changing simulation state."""
import numpy as np

def snapshot(view,dt,body_index,filters,surfaces,arr):
 forces,points,normals,separations,counts,starts=[arr(v) for v in view.get_contact_data(dt=dt)];contacts=[]
 for surface in surfaces:
  j=filters.index(surface);start=int(starts[body_index,j]);end=start+int(counts[body_index,j])
  for k in range(start,end):contacts.append(dict(surface=surface,force_N=float(np.asarray(forces[k]).reshape(-1)[0]),point_m=points[k].tolist(),normal=normals[k].tolist(),separation_m=float(np.asarray(separations[k]).reshape(-1)[0])))
 return contacts
