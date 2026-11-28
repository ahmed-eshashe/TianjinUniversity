"""Prevent contact-reference motion from reversing an overload-unloading command."""
import numpy as np

def resolve(contact,bias,previous_hand,loads,goals,force_deltas,lower,upper):
 contact=np.array(contact);bias=np.array(bias).copy();old=np.array(previous_hand);proposed=contact+bias;target=proposed.copy();active=[]
 for j in [1,2,3,5]:
  if loads[j]>goals[j]+.075:
   limit=old[j]+min(float(force_deltas[j]),0.)
   if target[j]>limit:target[j]=limit;active.append(j)
 adjusted=target-contact;assert np.all(adjusted>=np.array(lower)-1e-10) and np.all(adjusted<=np.array(upper)+1e-10),'Force unloading incompatible with original preload envelope'
 assert np.max(abs(target-old))<=.020001,'Original hand command step limit'
 return adjusted,dict(indices=active,proposed_target_rad=proposed.tolist(),resolved_target_rad=target.tolist(),scope='No extra closing while above operating force band; original preload, joint-rate and physical guards retained.')
