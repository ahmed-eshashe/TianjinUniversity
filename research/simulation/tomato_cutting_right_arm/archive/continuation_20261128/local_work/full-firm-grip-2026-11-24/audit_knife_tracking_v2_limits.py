from bounded_knife_tracking_v2 import *
from pathlib import Path
import json
P=Path(__file__).resolve().parent;H=np.eye(4);H[:3,3]=[.03,.02,.08];K=np.eye(4);rows=[]
for error in [np.zeros(3),np.array([0,.005,0]),np.array([.04,-.03,.05])]:
 for board in [.65,2.5,3.1,4.]:
  actual=K.copy();actual[:3,:3]=Rotation.from_rotvec(error).as_matrix();rc=np.zeros(3);tc=np.zeros(3);relief=0.;steps=[]
  for i in range(300):
   r=correct(H,K,actual,rc,tc,relief,board,supported=(i%17!=0),actualH=H);nr=np.array(r['rotation_correction_rad']);nt=np.array(r['translation_correction_m']);dr=float((Rotation.from_rotvec(nr)*Rotation.from_rotvec(rc).inv()).magnitude());dx=float(np.linalg.norm(nt-tc));assert dr<=MAX_RATE*.05+1e-10 and dx<=MAX_TRANSLATION_RATE*.05+1e-10 and np.linalg.norm(nr)<=MAX_ROTATION+1e-10 and np.linalg.norm(nt)<=MAX_TRANSLATION+1e-10;assert 0<=r['pressure_relief_m']<=MAX_TRANSLATION;assert np.linalg.norm(r['tracking_component_m'])<=MAX_TRANSLATION+1e-10;assert np.linalg.norm(np.array(r['tracking_component_m'])-np.array([0.,0.,0.] if i==0 else lastservo))<=MAX_TRANSLATION_RATE*.05+1e-10;lastservo=r['tracking_component_m'];steps.append([dr,dx]);rc,tc,relief=nr,nt,r['pressure_relief_m']
  rows.append(dict(error=error.tolist(),board_N=board,maximum_step=np.max(steps,axis=0).tolist(),final_rotation=rc.tolist(),final_translation=tc.tolist(),relief_m=relief))
(P/'knife_tracking_v2_limits_audit.json').write_text(json.dumps(dict(passed=True,cases=rows),indent=2));print('Passed',len(rows),'cases of300steps')

rc=np.zeros(3);relief=.0004;tc=np.array([0.,0.,.0001]);lastz=-.0003
for i in range(100):
 actualH=H.copy();actualH[2,3]+=.001
 r=correct(H,K,K,rc,tc,relief,3.5,actualH=actualH);z=r["tracking_component_m"][2];assert z>=lastz-1e-12;lastz=z;rc=np.array(r["rotation_correction_rad"]);tc=np.array(r["translation_correction_m"]);relief=r["pressure_relief_m"]
assert abs(lastz)<1e-12
print("Downward-integral recovery passed within original limits")

for shift in [[.002,0,0],[0,-.002,0],[0,0,.002]]:
 actual=K.copy();actual[:3,3]=shift;r=correct(H,K,actual,np.zeros(3),np.zeros(3),0.,1.0,actualH=H);assert np.array(r["tracking_component_m"])@np.array(shift)<0
print("Knife-position correction opposes drift")
