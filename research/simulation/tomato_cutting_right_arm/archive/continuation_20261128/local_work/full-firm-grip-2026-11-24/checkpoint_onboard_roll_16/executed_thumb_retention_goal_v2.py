"""Bounded force-target feedback; does not change actuator or safety limits."""
import numpy as np
from grasp_reference_v1 import GRASP_LOCAL

def adjust(requested, expectedK, actualK, thumb_normal_on_hand):
 goal=np.array(requested,dtype=float).copy();normal=np.array(thumb_normal_on_hand,dtype=float);norm=np.linalg.norm(normal)
 if norm<.9:return goal,0.
 normal/=norm
 # Contact normal points out of the knife toward the thumb. Increasing thumb
 # load pushes the knife opposite this normal; counter outward knife drift.
 outward_drift=float((np.array(actualK)[:3,3]+np.array(actualK)[:3,:3]@GRASP_LOCAL-np.array(expectedK)[:3,3]-np.array(expectedK)[:3,:3]@GRASP_LOCAL)@normal)
 extra=float(np.clip(1000.*outward_drift,0.,.5));goal[1]=min(goal[1]+extra,8.)
 return goal,extra
