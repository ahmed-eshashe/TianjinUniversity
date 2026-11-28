from pathlib import Path
import sys,json,tempfile,subprocess,shutil
import numpy as np
from finalize_archive import finalize
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'knife-pickup-recording-pilot-2026-11-18'))
from recorder import Recorder
R=Path(__file__).resolve().parent

def fixture(out):
 out.mkdir();names=[f'j{i}' for i in range(13)];w=Recorder(out/'recording',names,check_resources=False)
 for i in range(70):
  q=np.zeros(13,dtype=np.float32);w.append(step=960+i*96,phase=['approach','close','lift'][i] if i<3 else 'hold',rgb=np.zeros((3,4,3),np.uint8),depth=np.ones((3,4),np.float32),q=q,qd=q,previous_target=q,target=q)
 (out/'joint_names.json').write_text(json.dumps({'actor':names}))
 (out/'configuration.json').write_text(json.dumps({'args':{'output':str(out),'record_demo':True,'physics_hz':1920,'control_hz':20}}))
 (out/'result.json').write_text(json.dumps({'success':True,'maximum_contact_load_N':20,'last':{'phase':'hold','hold_s':3.1,'opposed':True,'support_N':0,'minimum_tool_height_m':.08,'sim_s':4.0}}))
if len(sys.argv)>1:
 fixture(Path(sys.argv[1]));import os;os._exit(0)
checks=[]
with tempfile.TemporaryDirectory(prefix='dom-finalization-v2-') as td:
 root=Path(td)
 for label in ['normal','nonzero_exit','missing_result','actor_failure','missing_frame','temporary_file','bad_binding','missing_terminal','bad_command_chain']:
  out=root/label
  code=subprocess.run([sys.executable,str(Path(__file__).resolve()),str(out)],check=True).returncode
  assert json.loads((out/'recording/metadata.json').read_text())['complete'] is False
  if label=='nonzero_exit':code=1
  if label=='missing_result':(out/'result.json').unlink()
  if label=='actor_failure':(out/'failure.txt').write_text('fixture failure')
  if label=='missing_frame':(out/'recording/000001.npz').unlink()
  if label=='temporary_file':(out/'recording/pending.tmp').write_text('partial')
  if label=='missing_terminal':
   p=out/'result.json';v=json.loads(p.read_text());v['last']['sim_s']=9.;p.write_text(json.dumps(v))
  if label=='bad_command_chain':
   p=out/'recording/000002.npz'
   with np.load(p) as z:d=dict(z)
   d['previous_target']=d['previous_target']+.001;d['action']=d['target']-d['previous_target'];np.savez_compressed(p,**d)
  try:result=finalize(out,code,root/'wrong' if label=='bad_binding' else out)
  except (AssertionError,FileNotFoundError):
   assert label!='normal';assert not json.loads((out/'recording/metadata.json').read_text())['complete'];checks.append(label+' rejected, remains incomplete')
  else:
   assert label=='normal' and result['complete'];checks.append('os._exit(0) child finalized by surviving parent')
   try:finalize(out,0,out)
   except AssertionError:checks.append('already-finalized overwrite rejected')
   else:raise AssertionError('overwrite')
(R/'offline_tests.json').write_text(json.dumps({'passed':True,'checks':checks,'native_physics':False},indent=2));print('PASS',len(checks),checks)
