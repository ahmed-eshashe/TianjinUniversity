"""Execute an unchanged frozen actor on a separately declared known-model evaluation."""
from pathlib import Path
import datetime, hashlib, json, os, signal, subprocess, sys, time

W = Path(__file__).resolve().parent
contract = json.loads((W/'EVALUATION_CONTRACT.json').read_text())
parent = Path(contract['parent_candidate'])
frozen = json.loads(parent.read_text())
P = parent.parent
plan = json.loads((W/'EVALUATION_PLAN.json').read_text())
manifest = json.loads((W/'fresh_test_manifest_v02.json').read_text())
cases = {e['id']: e for e in manifest['episodes']}
base = json.loads((W/'base_configuration.json').read_text())
run = W/'datasets/reachable_independent01'
assert not run.exists(), 'Preserve earlier evidence; no overwrite or implicit restart'
run.mkdir(parents=True)
rows = []

def verify_frozen():
    for filename, sha in {**frozen['hashes'], **contract['hashes']}.items():
        assert hashlib.sha256(Path(filename).read_bytes()).hexdigest()==sha, filename

def save_progress(current=None, finished=False, stop_reason=None):
    value=dict(updated=datetime.datetime.now().astimezone().isoformat(),current=current,
               completed=rows,total=len(contract['evaluation_order']),finished=finished,stop_reason=stop_reason)
    temp=run/'progress.tmp'
    temp.write_text(json.dumps(value,indent=2)+'\n')
    temp.replace(run/'progress.json')

def audit_success(out):
    result=json.loads((out/'result.json').read_text())
    assert result['success']
    final=result['last']
    assert final['phase']=='hold' and final['hold_s']>=3. and final['opposed']
    assert final['support_N']<.05 and final['minimum_tool_height_m']>.003
    assert result['maximum_contact_load_N']<=50.
    trajectory=json.loads((out/'trajectory.json').read_text())
    settled=[r for r in trajectory if r['phase']=='settle']
    assert settled and final['handle_height_m']>=settled[-1]['handle_height_m']+.05
    assert json.loads((out/'reset_audit.json').read_text())['one_pose_write_at_episode_reset_only']
    assert (out/'source.py').read_bytes()==Path(frozen['script']).read_bytes()
    prediction=json.loads((out/'visual_prediction.json').read_text())
    selection=json.loads((out/'grasp_profile_selection.json').read_text())
    assert prediction['accepted'] and not prediction['ground_truth_pose_input']
    assert not selection['external_family_or_rest_pose_input'] and not selection.get('manual_grip_override',False)
    assert prediction['checkpoint_sha256']==hashlib.sha256(Path(frozen['checkpoint']).read_bytes()).hexdigest()
    assert selection['checkpoint_sha256']==hashlib.sha256((P/'learned_models/supported_selector_v02/best.pt').read_bytes()).hexdigest()
    assert json.loads((out/'solver_order_audit.json').read_text())['solve_articulation_contact_last'] is True
    return dict(hold_s=final['hold_s'],handle_rise_mm=1000*(final['handle_height_m']-settled[-1]['handle_height_m']),
                minimum_tool_height_mm=1000*final['minimum_tool_height_m'],support_N=final['support_N'],
                max_contact_N=result['maximum_contact_load_N'],profile=selection['profile'],
                grasp_variant=selection['grasp_variant'],visual_confidence=selection['confidence'],
                max_transfer_slip_mm=1000*max(r.get('transfer_grip_center_slip_m',0.) for r in trajectory),
                max_transfer_rotation_deg=180/3.141592653589793*max(r.get('transfer_rotation_rad',0.) for r in trajectory))

stop_reason=None
save_progress()
try:
    for case_id in contract['evaluation_order']:
        verify_frozen()
        ep=cases[case_id]
        out=run/case_id
        assert not out.exists()
        settings={**base,'output':str(out),'scene':ep['scene'],'dx':ep['dx'],'dy':ep['dy'],
                  'yaw_deg':ep['yaw_deg'],'rest_roll_deg':ep['rest_roll_deg']}
        assert not settings['teacher_target'] and settings['teacher_along_shift']==0. and settings['teacher_wrist_yaw_deg']==0.
        assert settings['policy'] is None and settings['visual_checkpoint']==frozen['checkpoint']
        for key,value in frozen['execution_contract'].items():
            assert settings[key]==value,(key,settings[key],value)
        command=[sys.executable,'-u',frozen['script']]
        for key,value in settings.items():
            if isinstance(value,bool):
                if value: command.append('--'+key.replace('_','-'))
            elif value is not None:
                command += ['--'+key.replace('_','-'),str(value)]
        save_progress(case_id)
        started=time.monotonic()
        timed_out=False
        with (run/(case_id+'.log')).open('w') as log:
            child=subprocess.Popen(command,cwd=P,stdout=log,stderr=subprocess.STDOUT,start_new_session=True,
                                   env={**os.environ,'OPENBLAS_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1'})
            try:
                returncode=child.wait(timeout=1200)
            except subprocess.TimeoutExpired:
                timed_out=True
                os.killpg(child.pid,signal.SIGINT)
                try: returncode=child.wait(timeout=30)
                except subprocess.TimeoutExpired:
                    os.killpg(child.pid,signal.SIGTERM)
                    returncode=child.wait(timeout=30)
        failure=None
        if (out/'failure.txt').exists():
            failure=(out/'failure.txt').read_text().splitlines()[-1]
        if timed_out: failure='Native timeout; qualification incomplete'
        success=False
        metrics={}
        if returncode==0 and not failure and (out/'result.json').exists():
            try:
                metrics=audit_success(out)
                success=True
            except (AssertionError,KeyError,ValueError) as error:
                failure='Result audit failed: '+repr(error)
        elif failure is None:
            failure=f'Native process exited {returncode} without a complete result'
        row=dict(id=case_id,family=ep['family'],face=ep['rest_roll_deg'],split='test',success=success,
                 teacher=False,wall_s=time.monotonic()-started,failure=failure,metrics=metrics)
        rows.append(row)
        print(json.dumps(row),flush=True)
        save_progress()
        group=[e for e in manifest['episodes'] if e['family']==ep['family'] and e['rest_roll_deg']==ep['rest_roll_deg']]
        group_rows=[r for r in rows if r['family']==ep['family'] and r['face']==ep['rest_roll_deg']]
        exhausted=len(group_rows)==len(group) and not any(r['success'] for r in group_rows)
        safety=any(token in (failure or '') for token in plan['zero_safety_violation_tokens'])
        infrastructure=timed_out or (failure or '').startswith(('Result audit failed','Native process exited'))
        if len(rows)-sum(r['success'] for r in rows)>len(cases)-plan['minimum_passes'] or exhausted or safety or infrastructure:
            stop_reason='Gate impossible or safety/infrastructure stop; attempted evidence preserved'
            print(stop_reason,flush=True)
            break
    verify_frozen()
    (run/'results.json').write_text(json.dumps(rows,indent=2)+'\n')
    save_progress(finished=True,stop_reason=stop_reason)
except BaseException:
    save_progress(finished=True,stop_reason='Runner interrupted or integrity check failed; inspect logs before recovery')
    raise
