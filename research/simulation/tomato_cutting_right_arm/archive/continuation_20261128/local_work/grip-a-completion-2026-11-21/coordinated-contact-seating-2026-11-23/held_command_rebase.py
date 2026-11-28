"""Offline-prepared bounded internal reparameterization; applied commands unchanged."""
import numpy as np

def step(feedforward,bias,fixed_command,measured_contact_target):
 ff=np.array(feedforward,dtype=float).copy();old_bias=np.array(bias,dtype=float);fixed=np.array(fixed_command,dtype=float);desired=np.array(measured_contact_target,dtype=float);target_bias=fixed[1:5]-desired[1:5];lo=np.array([0.,0.,0.,-.028]);hi=np.array([.1,.1,.1,0.]);assert np.all(target_bias>=lo) and np.all(target_bias<=hi),'Measured contact target cannot represent held command within original preload bounds'
 assert np.max(abs(ff[1:5]+old_bias[1:5]-fixed[1:5]))<1e-12,'Initial held command representation differs'
 increment=np.clip(desired[1:5]-ff[1:5],-.0001,.0001);ff[1:5]+=increment;new_bias=old_bias.copy();new_bias[1:5]=fixed[1:5]-ff[1:5]
 assert np.max(abs(increment))<=.0001+1e-12,'Original feedforward step exceeded'
 assert np.max(abs(new_bias[1:5]-old_bias[1:5]))<=.0002+1e-12,'Original feedback step exceeded'
 assert np.all(new_bias[1:5]>=lo) and np.all(new_bias[1:5]<=hi),'Original preload bounds exceeded'
 assert np.array_equal((ff[1:5]+new_bias[1:5]).astype(np.float32),fixed[1:5].astype(np.float32)),'Applied float32 held command changes'
 return ff,new_bias
