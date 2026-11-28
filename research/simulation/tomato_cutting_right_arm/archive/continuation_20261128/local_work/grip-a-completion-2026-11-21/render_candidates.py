import json,sys,numpy as np
from cooked_model import Model,R
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation as Rot
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
m=Model();display=Rot.from_euler('x',90,degrees=True).as_matrix()
for filename in sys.argv[1:]:
 p=json.loads((R/filename).read_text());r=np.array(p['hand_rotation_in_knife']);t=np.array(p['hand_root_in_knife_m']);links=m.hand.transforms(p['joint_rad']);meshes={n:(v@links[n][:3,:3].T+links[n][:3,3])@r.T+t for n,(v,eq) in m.hand.meshes.items()};items=[('handle',m.handle[0]),('blade',m.blade[0]),*meshes.items()]
 fig=plt.figure(figsize=(14,5),facecolor='#eef2f6')
 for j,(elev,az) in enumerate([(30,-60),(30,110)]):
  ax=fig.add_subplot(1,2,j+1,projection='3d');ax.set_facecolor('#eef2f6')
  for n,v in items:
   vv=v@display.T;h=ConvexHull(vv);color=('#543c29' if n=='handle' else '#b8c6d2' if n=='blade' else '#e3a34c' if 'thumb' in n else '#5c91be' if 'hand_base' not in n else '#d9e0e5');light=np.array([-.4,-.5,.8]);light/=np.linalg.norm(light);intensity=.5+.5*np.maximum(h.equations[:,:3]@light,0);colors=np.array(matplotlib.colors.to_rgb(color))[None,:]*intensity[:,None];ax.add_collection3d(Poly3DCollection(vv[h.simplices],facecolors=colors))
  allv=np.concatenate([v@display.T for _,v in items]);cen=(allv.min(0)+allv.max(0))/2;rad=max(np.ptp(allv,axis=0))/2+.015
  ax.set_xlim(cen[0]-rad,cen[0]+rad);ax.set_ylim(cen[1]-rad,cen[1]+rad);ax.set_zlim(cen[2]-rad,cen[2]+rad);ax.set_box_aspect([1,1,1],zoom=1.65);ax.view_init(elev=elev,azim=az);ax.set_axis_off();ax.set_proj_type('ortho')
 fig.suptitle(filename.removesuffix('.json').replace('_',' '),fontsize=18);fig.text(.5,.035,'Geometry preview only; see native test report for validation. Grey palm / blue fingers / gold thumb',ha='center');fig.subplots_adjust(left=0,right=1,bottom=.08,top=.9,wspace=0);fig.savefig(R/(filename.removesuffix('.json')+'_views.png'),dpi=140);plt.close(fig)
