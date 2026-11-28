import json,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from scipy.spatial import ConvexHull
from cooked_model import Model,R
m=Model();d=json.loads((R/'qualified_family_315.json').read_text());c=d['candidate'];row=d['cases'][1];K=np.array(row['pose']['knife_world']);rr=np.array(c['hand_rotation_in_knife']);tt=np.array(c['hand_root_in_knife_m']);q=np.array(c['joint_rad']);world=m.world(rr,tt,q)
colors={'palm':'#dd7c27','thumb':'#b23a48','index':'#237fa7','middle':'#349569','ring':'#9567b1','pinky':'#aaaaaa'}
fig=plt.figure(figsize=(12,6),facecolor='white');ax=fig.add_subplot(121,projection='3d');points=[]
def draw(v,color,alpha):
 v=v@K[:3,:3].T+K[:3,3];points.append(v);h=ConvexHull(v);ax.add_collection3d(Poly3DCollection(v[h.simplices],facecolor=color,edgecolor='#303030',linewidth=.15,alpha=alpha))
for v in m.handle:draw(v,'#313a43',1)
for v in m.blade:draw(v,'#b4c4cf',.75)
for n,vs in world.items():
 part='palm' if 'hand_base_link' in n else n.removeprefix('right_rh_').split('_')[0]
 for v in vs:draw(v,colors.get(part,'#aaa'),.38)
p=np.concatenate(points);centre=(p.min(0)+p.max(0))/2;span=max(np.ptp(p,axis=0))*.55
ax.set_xlim(centre[0]-span,centre[0]+span);ax.set_ylim(centre[1]-span,centre[1]+span);ax.set_zlim(centre[2]-span,centre[2]+span);ax.set_box_aspect([1,1,1],zoom=1.65);ax.view_init(24,-45);ax.set_axis_off();ax.set_title('Cooked collision geometry\nPalm and four supporting fingers',fontsize=12)
b=fig.add_subplot(122);vals=row['gravity']['part_normal_N'][:5];labels=['Palm','Thumb','Index','Middle','Ring'];b.barh(labels,vals,color=[colors[x.lower()] for x in labels]);b.invert_yaxis();b.set_xlabel('Predicted normal force (N) — static model');b.spines[['top','right']].set_visible(False)
for i,v in enumerate(vals):b.text(v+.035,i,f'{v:.2f} N',va='center',fontsize=10)
b.set_xlim(0,max(vals)*1.25);b.set_title('Endpoint model passes\nMinimum surface clearance: 11.97 mm',fontsize=12)
fig.suptitle('Alternative palm-seated grip — offline candidate',fontsize=17);fig.text(.5,.035,'Not a simulation result. Acquisition path and dynamic finger support remain unvalidated.',ha='center',fontsize=11,color='#813333');fig.tight_layout(rect=[0,.07,1,.91]);fig.savefig(R/'selected_palm_grip.png',dpi=170)
