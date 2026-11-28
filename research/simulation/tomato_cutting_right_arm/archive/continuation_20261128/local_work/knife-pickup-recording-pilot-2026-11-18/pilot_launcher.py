"""Prepare by default. Execution requires explicit --execute after collection authorization."""
from pathlib import Path
import argparse,ast,hashlib,json,sys,os,datetime
from recorder import Recorder
ROOT=Path(__file__).resolve().parent
W=Path('/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_approach_20261115_v52')
E=W.parent/'vision_knife_pickup_guarded_qualification_20261115_v53'
def prepare(case_id):
    freeze=json.loads((ROOT/'freeze.json').read_text())
    for p,h in freeze.items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h,p
    manifest=json.loads((ROOT/'fresh_test_manifest.json').read_text())
    ep=next(e for e in manifest['episodes'] if e['id']==case_id)
    settings=json.loads((E/'base_configuration.json').read_text())
    settings.update({k:ep[k] for k in ['scene','dx','dy','yaw_deg','rest_roll_deg']})
    settings['record_demo']=True
    output=ROOT/'runs'/(case_id+'_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f'))
    settings['output']=str(output)
    actor=W/'actor_guarded_approach_v02.py';source=actor.read_text();tree=ast.parse(source)
    fn=next(n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name=='save_demo_observation')
    lines=source.splitlines(keepends=True)
    replacement=""" def save_demo_observation():
  if '_record_writer' not in globals():
   globals()['_record_writer']=Recorder(out/'recording',[r.joint_names[i] for i in controlled],args.physics_hz,args.control_hz)
  rgb,depth=current_images()
  _record_writer.append(step=step,phase=phase,rgb=rgb,depth=depth,q=r.data.joint_pos.torch[0,controlled].numpy().copy(),qd=r.data.joint_vel.torch[0,controlled].numpy().copy(),previous_target=last_command[0,controlled].numpy().copy(),target=target[0,controlled].numpy().copy())
"""
    patched=''.join(lines[:fn.lineno-1])+replacement+''.join(lines[fn.end_lineno:])
    # Prove all syntax outside the recorder function remains identical.
    def stripped(s):
        t=ast.parse(s)
        for n in ast.walk(t):
            if isinstance(n,ast.FunctionDef) and n.name=='save_demo_observation':n.body=[ast.Pass()]
        return ast.dump(t,include_attributes=False)
    assert stripped(source)==stripped(patched)
    return actor,patched,settings,output
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--case',required=True);a.add_argument('--execute',action='store_true');args=a.parse_args()
    actor,source,settings,out=prepare(args.case)
    if not args.execute:
        print(json.dumps(dict(status='PREPARED_ONLY_NO_SIMULATION',case=args.case,output=str(out),settings=settings),indent=2));sys.exit(0)
    # This branch is intentionally NOT exercised by offline validation.
    out.mkdir(parents=True,exist_ok=False)
    (out/'instrumented_actor.py').write_text(source)
    (out/'recording_provenance.json').write_text(json.dumps(dict(original_actor=str(actor),original_sha256=hashlib.sha256(actor.read_bytes()).hexdigest(),instrumented_sha256=hashlib.sha256(source.encode()).hexdigest(),settings=settings,patch_scope='save_demo_observation body only'),indent=2))
    sys.argv=[str(actor)]
    for k,v in settings.items():
        if isinstance(v,bool):
            if v:sys.argv.append('--'+k.replace('_','-'))
        elif v is not None:sys.argv.extend(['--'+k.replace('_','-'),str(v)])
    sys.path.insert(0,str(W));os.chdir(W)
    scope={'__name__':'__main__','__file__':str(actor),'Recorder':Recorder}
    try:exec(compile(source,str(actor),'exec'),scope)
    finally:
        writer=scope.get('_record_writer')
        if writer is not None:
            result=json.loads((out/'result.json').read_text()) if (out/'result.json').exists() else {}
            writer.finish(result.get('success',False),None if result.get('success') else 'Actor did not complete successfully; inspect failure.txt')
