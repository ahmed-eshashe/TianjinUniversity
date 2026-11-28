from pathlib import Path
import sys,json,numpy as np
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation
from pxr import Usd,UsdGeom
W=Path(__file__).resolve().parent;sys.path[:0]=['/home/omen/teamwork_projects/tomato_cutting_right_arm/scripts','/home/omen/teamwork_projects/tomato_cutting_right_arm/rl'];from plan_contact_seating import HandGeometry
s=Usd.Stage.Open(str(W/'medium_original_handle_v01.usda'));m=HandGeometry(s);p=W/'datasets/v40_finger_load_sharing_teacher/train_medium_face180_00';n=json.loads((p/'joint_names.json').read_text())['all'];tr=json.loads((p/'trajectory.json').read_text());d=min(tr,key=lambda x:abs(x['sim_s']-11.8));hn=['right_rh_thumb_cmc_yaw','right_rh_thumb_cmc_pitch','right_rh_index_mcp_pitch','right_rh_middle_mcp_pitch','right_rh_ring_mcp_pitch','right_rh_pinky_mcp_pitch'];q=np.array([d['q'][n.index(x)] for x in hn])
def M(p):
 t=np.eye(4);t[:3,:3]=Rotation.from_quat(p[3:]).as_matrix();t[:3,3]=p[:3];return t
H=M(d['hand_pose']);K=M(d['knife_pose']);v=np.array(UsdGeom.Mesh(s.GetPrimAtPath('/dual_ar5_o6/MountedKnife/CollisionHandle')).GetPointsAttr().Get());hh=ConvexHull(v);v=v[hh.vertices];rows=[]
for label,end in [('tuck',1.15),('open_delta',None)]:
 gaps=[];board=[]
 for a in np.linspace(0,1,31):
  z=q.copy();z[2:5]=(1-a)*q[2:5]+a*(np.full(3,end) if end is not None else q[2:5]-.15);T=m.transforms(z)
  for name in ['right_rh_'+f+'_'+l for f in ['index','middle','ring'] for l in ['proximal','distal']]:
   B=H@T[name];P=np.linalg.inv(K)@B;points,eq=m.meshes[name];pv=points@P[:3,:3].T+P[:3,3];ov=(v-P[:3,3])@P[:3,:3];gap=max(float((ov@eq[:,:3].T+eq[:,3]).min(0).max()),float((pv@hh.equations[:,:3].T+hh.equations[:,3]).min(0).max()));gaps.append(gap);board.append(float((points@B[:3,:3].T+B[:3,3])[:,2].min()))
 row=dict(mode=label,min_handle_clearance_m=min(gaps),min_board_clearance_m=min(board),reference_sim_s=d['sim_s']);rows.append(row);print(row)
(W/'reports/inactive_finger_paths_v01.json').write_text(json.dumps(rows,indent=2))
