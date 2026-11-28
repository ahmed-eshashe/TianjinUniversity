import json,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from scipy.spatial import ConvexHull
from transition_checks import m,R
source=json.loads((R/'assembled_route.json').read_text());nodes=source['nodes'];last=nodes[-1];c=last['candidate'];K=np.array(c['cutting_pose']);w=m.world(np.array(c['hand_rotation_in_knife']),np.array(c['hand_root_in_knife_m']),np.array(c['joint_rad']));colors={'palm':'#dc812a','thumb':'#b84855','index':'#328bb6','middle':'#3c9e77','ring':'#8b6ab7','pinky':'#a9a9a9'};fig=plt.figure(figsize=(13,6),facecolor='white');ax=fig.add_subplot(121,projection='3d');points=[]
def draw(v,color,alpha):
 v=v@K[:3,:3].T+K[:3,3];points.append(v);h=ConvexHull(v);ax.add_collection3d(Poly3DCollection(v[h.simplices],facecolor=color,edgecolor='#333',linewidth=.17,alpha=alpha))
for v in m.handle:draw(v,'#303b44',1)
for v in m.blade:draw(v,'#b9c8d1',.7)
for n,vs in w.items():
 part='palm' if 'hand_base_link' in n else n.removeprefix('right_rh_').split('_')[0]
 for v in vs:draw(v,colors.get(part,'#aaa'),.4)
p=np.concatenate(points);centre=(p.min(0)+p.max(0))/2;span=max(np.ptp(p,axis=0))*.55;ax.set_xlim(centre[0]-span,centre[0]+span);ax.set_ylim(centre[1]-span,centre[1]+span);ax.set_zlim(centre[2]-span,centre[2]+span);ax.set_box_aspect([1,1,1],zoom=1.6);ax.view_init(24,-45);ax.set_axis_off();ax.set_title('Final candidate: palm + four supporting digits\nActual cooked collision geometry',fontsize=12)
b=fig.add_subplot(122);gaps=[x['strict_force']['palm_gap_m']*1000 for x in nodes];b.scatter(range(len(gaps)),gaps,s=28,color='#247a9a');b.set_xlabel('Candidate pose index (not time)');b.set_ylabel('Palm–handle separation (mm)');b.set_ylim(-1,40);b.spines[['top','right']].set_visible(False);b.set_title('38 sampled poses pass the offline checks',fontsize=12);b.annotate(f'{gaps[-1]:.3f} mm',xy=(len(gaps)-1,gaps[-1]),xytext=(25,8),arrowprops=dict(arrowstyle='->'),fontsize=12);b.axhline(0,color='#bbb',lw=.7);fig.suptitle('Planned pre-lift palm seating — offline only',fontsize=17);fig.text(.5,.035,'No native pickup or training performed. Motion between poses and initial grasp acquisition still need validation.',ha='center',fontsize=10,color='#813333');fig.tight_layout(rect=[0,.07,1,.92]);fig.savefig(R/'planned_palm_seating.png',dpi=170)
