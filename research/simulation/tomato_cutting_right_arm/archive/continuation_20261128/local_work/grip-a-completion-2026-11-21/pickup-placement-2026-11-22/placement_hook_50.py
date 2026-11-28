# Fixed engineering calibration applied to the current visual prediction before approach.
def apply_isolated_placement():
 global pre_hand,row
 import json as placement_json
 from pathlib import Path as PlacementPath
 placement_plan=placement_json.loads(PlacementPath('/home/omen/Documents/ChatGPT/shahod work/grip-a-completion-2026-11-21/pickup-placement-2026-11-22/placement_route_audit_50.json').read_text())
 if not placement_plan['passed']:raise ValueError('Placement geometry gate not passed')
 if grasp_profile!='tripod_medium' or image_selected_profile!='tripod_medium':raise ValueError('Placement calibration only screened for medium face-0 pickup')
 placement_original=np.array(prediction['hand_target_world']);placement_selected=placement_original@np.array(placement_plan['visual_hand_local_transform']);prediction['hand_target_world']=placement_selected.tolist();pre_hand=np.array(placement_plan['pre_hand_joint_rad']);row=dict(row);row['pre_hand_joint_rad']=pre_hand.tolist()
 (out/'isolated_placement.json').write_text(placement_json.dumps(dict(scope='Fixed local wrist transform and preshape calibration applied to current image prediction. Engineering diagnostic, not a newly learned policy. No object-state input used to select runtime target.',original_visual_target=placement_original.tolist(),selected_target=placement_selected.tolist(),pre_hand_joint_rad=pre_hand.tolist(),local_transform=placement_plan['visual_hand_local_transform'],physics_and_safety_limits_unchanged=True),indent=2))
apply_isolated_placement()
