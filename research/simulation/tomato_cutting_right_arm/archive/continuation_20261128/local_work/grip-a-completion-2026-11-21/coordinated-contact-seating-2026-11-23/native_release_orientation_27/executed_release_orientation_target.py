"""Isolated quarter-gain orientation recovery; original limits retained."""
import numpy as np
from scipy.spatial.transform import Rotation
from recovery_gap_target import tracked_target

def target(candidate,K,H,seed,rc,tc):
 full=tracked_target(candidate,K,H,seed,rc,tc,advance=True,translation_advance=False,translation_recovery=False)
 assert full['passed'],'Orientation target rejected'
 old=Rotation.from_rotvec(rc);difference=(Rotation.from_rotvec(full['rotation_correction_world_rad'])*old.inv()).as_rotvec()
 new=(Rotation.from_rotvec(.25*difference)*old).as_rotvec()
 return tracked_target(candidate,K,H,seed,new,tc,advance=False,translation_advance=False,translation_recovery=False)
