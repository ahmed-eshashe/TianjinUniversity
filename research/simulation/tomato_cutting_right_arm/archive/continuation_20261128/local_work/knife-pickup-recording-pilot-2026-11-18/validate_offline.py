from pathlib import Path
import json,tempfile,numpy as np
from recorder import Recorder
ROOT=Path(__file__).resolve().parent
checks=[]
with tempfile.TemporaryDirectory(prefix='dom-recorder-test-') as td:
    names=[f'joint_{i}' for i in range(13)]
    rgb=np.zeros((4,6,3),dtype=np.uint8);rgb[1,2]=[1,2,3]
    depth=np.ones((4,6),dtype=np.float32);depth[0,0]=np.inf
    q=np.zeros(13,dtype=np.float32)
    rec=Recorder(Path(td)/'synthetic',names,check_resources=False)
    def row(step,previous,target):return dict(step=step,phase='fixture',rgb=rgb,depth=depth,q=q,qd=q,previous_target=previous,target=target)
    rec.append(**row(960,q,q+.001));rec.append(**row(1056,q+.001,q+.002))
    with np.load(rec.path/'000000.npz',allow_pickle=False) as f:
        assert np.array_equal(f['rgb'],rgb) and np.array_equal(f['depth'],depth)
        assert not f['depth_valid'][0,0] and float(f['sim_s'])==.5
    checks.append('lossless roundtrip, invalid-depth mask, pre-step timestamp')
    for label,data in [('bad cadence',row(1057,q+.002,q+.003)),('broken command chain',row(1152,q,q+.001)),('oversized action',row(1152,q+.002,q+.1)),('nonfinite command',row(1152,q+.002,q+np.nan))]:
        try:rec.append(**data)
        except AssertionError:checks.append('rejected '+label)
        else:raise AssertionError(label)
    assert rec.count==2
    rec.finish(True);assert json.loads((rec.path/'metadata.json').read_text())['complete']
    checks.append('atomic completion and rejected rows do not increment count')
    try:Recorder(rec.path,names,check_resources=False)
    except FileExistsError:checks.append('overwrite refused')
    else:raise AssertionError('overwrite')
    inventory=json.loads((ROOT.parent/'learning-readiness-2026-11-18/data_inventory.json').read_text())
    for entry in inventory:
        with np.load(entry['path'],allow_pickle=False) as d:
            # Re-encode only two existing frames, not new simulator data.
            rec=Recorder(Path(td)/('existing_'+str(len(checks))),names,check_resources=False)
            rgbold=d['rgb'];depthold=d['depth']
            for i in range(2):
                rec.append(step=round(float(d['sim_s'][i])*1920),phase='historical_unknown',rgb=rgbold[i],depth=depthold[i],q=d['q'][i],qd=d['qd'][i],previous_target=d['previous_target'][i],target=d['target'][i])
            checks.append('existing archive roundtrip '+entry['path'])
    incomplete=Recorder(Path(td)/'interrupted',names,check_resources=False)
    assert not json.loads((incomplete.path/'metadata.json').read_text())['complete']
    checks.append('unfinished recording remains incomplete')
(ROOT/'offline_validation.json').write_text(json.dumps(dict(passed=True,checks=checks,native_execution=False,training=False,limitations=['No native render freshness check','No measured recorder-on/off physics equivalence','Resource-stop branches not stress-tested']),indent=2))
print('PASS',len(checks),'offline checks; no native execution')
