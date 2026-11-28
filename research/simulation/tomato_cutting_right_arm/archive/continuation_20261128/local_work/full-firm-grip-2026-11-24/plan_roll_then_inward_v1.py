"""One authored continuous roll/inward path, planned before any motion."""
from recruitment_screen import *
from plan_subset_axis_roll_v1 import plan as roll_plan
from plan_subset_flat_entry_v2 import plan as flat_plan

def pose(M):
 M=np.array(M);return np.r_[M[:3,3],Rotation.from_matrix(M[:3,:3]).as_quat()].tolist()

def plan(state,actor_ids,authored_knife_reference=None):
 roll=roll_plan(state,actor_ids,authored_knife_reference);assert roll['passed'];end=roll['samples'][-1];synthetic=dict(state);q=np.array(state['q']).copy();command=np.array(state['target_q']).copy();q[actor_ids[:7]]=end['candidate']['arm_q'];q[actor_ids[7:]]=end['contact_q'];command[actor_ids[:7]]=end['candidate']['arm_q'];command[actor_ids[7:]]=end['force']['command'];synthetic.update(q=q.tolist(),target_q=command.tolist(),knife_pose=pose(end['candidate']['cutting_pose']),hand_pose=pose(end['hand_world']));flat=flat_plan(synthetic,actor_ids,end['candidate']['cutting_pose']);assert flat['passed'];first=flat['samples'][0];continuity=dict(hand_matrix_error=float(np.max(abs(np.array(end['hand_world'])-first['hand_world']))),knife_matrix_error=float(np.max(abs(np.array(end['candidate']['cutting_pose'])-first['candidate']['cutting_pose']))),contact_joint_error=float(np.max(abs(np.array(end['contact_q'])-first['contact_q']))));assert continuity['hand_matrix_error']<1e-9 and continuity['knife_matrix_error']<1e-9 and continuity['contact_joint_error']<1e-5
 nodes=[]
 for n in roll['samples']:nodes.append(dict(n,stage='roll'))
 for n in flat['samples'][1:]:nodes.append(dict(n,path_fraction=1.+n['path_fraction'],degrees=1.,stage='inward'))
 return dict(passed=True,samples=nodes,authored_axis_world=roll['authored_axis_world'],authored_start_knife_reference=roll['authored_start_knife_reference'],join_continuity=continuity,flat_motion_checks=flat['directed_motion_checks'],scope='Entire nominal roll and inward trajectory authored before execution from original reference. Synthetic junction state is planning geometry only; never written to simulation. Feedback/preload state must persist across junction; no reference resets.')
