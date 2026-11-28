"""Post-exit supervisor finalization. Never invoked against historical archives."""
from pathlib import Path
import json,hashlib,os
import numpy as np

def write_json(path,value):
    tmp=path.with_suffix('.tmp')
    with tmp.open('x') as f:
        json.dump(value,f,indent=2);f.flush();os.fsync(f.fileno())
    os.replace(tmp,path)
    fd=os.open(path.parent,os.O_RDONLY)
    try:os.fsync(fd)
    finally:os.close(fd)

def finalize(output,exit_code,expected_output):
    out=Path(output).resolve()
    assert out==Path(expected_output).resolve(),'Output binding mismatch'
    folder=out/'recording';meta=json.loads((folder/'metadata.json').read_text())
    assert not meta['complete'],'Refuse already finalized archive'
    assert exit_code==0,'Native process did not exit successfully'
    assert not(out/'failure.txt').exists(),'Actor failure present'
    result=json.loads((out/'result.json').read_text());last=result['last']
    assert result['success'] is True and last['phase']=='hold' and last['hold_s']>=3
    assert last['opposed'] and last['support_N']<.05 and last['minimum_tool_height_m']>.003
    assert result['maximum_contact_load_N']<=50
    cfg=json.loads((out/'configuration.json').read_text())['args']
    assert Path(cfg['output']).resolve()==out and cfg['record_demo'] is True
    assert cfg['physics_hz']==meta['physics_hz']==1920 and cfg['control_hz']==meta['control_hz']==20
    names=json.loads((out/'joint_names.json').read_text())['actor']
    assert names==meta['joint_names'] and len(set(names))==13
    files=sorted(folder.glob('*.npz'));assert len(files)==meta['count'] and len(files)>0
    assert not list(folder.glob('*.tmp')),'Uncommitted files'
    previous=None;step_prev=None;first=None;manifest=[];phases=set()
    for i,p in enumerate(files):
        assert p.name==f'{i:06d}.npz','Noncontiguous files'
        with np.load(p,allow_pickle=False) as d:
            assert set(d.files)==set('step sim_s phase rgb depth depth_valid q qd previous_target target action'.split())
            step=int(d['step']);t=float(d['sim_s']);phase=str(d['phase']);phases.add(phase)
            assert step%96==0 and abs(t-step/1920)<1e-9
            if first is None:first=step
            assert step_prev is None or step-step_prev==96
            assert d['rgb'].dtype==np.uint8 and d['rgb'].ndim==3 and d['rgb'].shape[-1]==3
            assert d['depth'].shape==d['rgb'].shape[:2] and d['depth_valid'].shape==d['depth'].shape
            valid=np.isfinite(d['depth'])&(d['depth']>0)&(d['depth']<3)
            assert np.array_equal(valid,d['depth_valid'])
            for k in ['q','qd','previous_target','target','action']:assert d[k].shape==(13,) and np.isfinite(d[k]).all()
            assert previous is None or np.allclose(previous,d['previous_target'],rtol=0,atol=1e-7)
            assert np.allclose(d['action'],d['target']-d['previous_target'],rtol=0,atol=1e-7)
            assert np.all(np.abs(d['action'])<=np.array([.04]*7+[.02]*6)+1e-6)
            previous=d['target'].copy();step_prev=step
        manifest.append({'file':p.name,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
    assert first==960,'Missing initial observation'
    assert phase=='hold' and 0<float(last['sim_s'])-t<=.05+1/1920+1e-8,'Missing terminal observations'
    assert {'approach','close','lift','hold'}<=phases,'Missing phases'
    proof={'schema':2,'count':len(files),'frames':manifest,'result_sha256':hashlib.sha256((out/'result.json').read_bytes()).hexdigest(),'configuration_sha256':hashlib.sha256((out/'configuration.json').read_bytes()).hexdigest(),'exit_code':exit_code,'scope':'Supervisor verified successful process and archive; not independent reproduction of all task guards'}
    assert not(folder/'completion_manifest.json').exists()
    write_json(folder/'completion_manifest.json',proof)
    meta.update(complete=True,success=True,finalized_by='post_exit_supervisor_v2',completion_manifest_sha256=hashlib.sha256((folder/'completion_manifest.json').read_bytes()).hexdigest())
    write_json(folder/'metadata.json',meta)
    return {'complete':True,'success':True,'frames':len(files)}
