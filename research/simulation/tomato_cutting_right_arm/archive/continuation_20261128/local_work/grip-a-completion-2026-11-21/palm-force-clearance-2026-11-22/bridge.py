from search import *
from scipy.spatial.transform import Slerp
oldrows=json.loads((OLD/'dense_route_v4.json').read_text())['samples'];left=oldrows[-2];middle=next(x for x in json.loads((P/'search_results.json').read_text()) if x['passed']);right=json.loads((OLD/'assembled_route.json').read_text())['nodes'][27]

def interpolated(a,b,f):
 c={}
 for k in ['hand_root_in_knife_m','joint_rad']:c[k]=((1-f)*np.array(a[k])+f*np.array(b[k])).tolist()
 c['hand_rotation_in_knife']=Slerp([0,1],Rotation.from_matrix([a['hand_rotation_in_knife'],b['hand_rotation_in_knife']]))(f).as_matrix().tolist();ka=np.array(a['cutting_pose']);kb=np.array(b['cutting_pose']);K=(1-f)*ka+f*kb;K[:3,:3]=Slerp([0,1],Rotation.from_matrix([ka[:3,:3],kb[:3,:3]]))(f).as_matrix();K[2,3]=-min((np.concatenate(m.handle+m.blade)@K[:3,:3].T)[:,2]);c['cutting_pose']=K.tolist();return c
if __name__=='__main__':
 rows=[];seed=left['audit']['arm_q'];stop=False
 for segment,(a,b) in enumerate([(left,middle),(middle,right)]):
  for f in [.125,.25,.375,.5,.625,.75,.875,1.]:
   c=interpolated(a['candidate'],b['candidate'],f);r=validate(c,seed)
   if not r['passed']:c=refit(c);r=validate(c,seed)
   r.update(segment=segment,fraction=f);rows.append(r);print(segment,f,r['passed'],r['audit'].get('actual_palm_gap_m'),flush=True);(P/'bridge_results.json').write_text(json.dumps(dict(samples=rows,complete=False),indent=2))
   if not r['passed']:stop=True;break
   seed=r['audit']['arm_q']
  if stop:break
 d=json.loads((P/'bridge_results.json').read_text());d['complete']=not stop;(P/'bridge_results.json').write_text(json.dumps(d,indent=2))
