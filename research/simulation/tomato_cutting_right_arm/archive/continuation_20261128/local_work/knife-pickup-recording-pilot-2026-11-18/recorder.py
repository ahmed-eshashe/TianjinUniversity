"""Bounded, atomic per-frame recorder; no simulator imports or controller writes."""
from pathlib import Path
import json, os, shutil
import numpy as np

def atomic_json(path, value):
    temp=path.with_suffix('.tmp');temp.write_text(json.dumps(value,indent=2));os.replace(temp,path)

class Recorder:
    def __init__(self,path,joint_names,physics_hz=1920,control_hz=20,check_resources=True):
        self.path=Path(path);self.path.mkdir(parents=True,exist_ok=False)
        assert len(joint_names)==13 and len(set(joint_names))==13
        assert physics_hz%control_hz==0
        self.hz=physics_hz;self.stride=physics_hz//control_hz;self.count=0
        self.previous=None;self.last_step=None;self.check_resources=check_resources
        self.meta=dict(schema=1,joint_names=list(joint_names),physics_hz=physics_hz,control_hz=control_hz,complete=False,count=0,
                       timing='Images and joint state read before upcoming command submission; render does not intentionally advance physics. Native freshness not yet qualified.')
        atomic_json(self.path/'metadata.json',self.meta)
    def append(self,*,step,phase,rgb,depth,q,qd,previous_target,target):
        if self.check_resources:
            if shutil.disk_usage(self.path).free<10*2**30:raise RuntimeError('Disk reserve below 10 GiB')
            available=int(next(l.split()[1] for l in Path('/proc/meminfo').read_text().splitlines() if l.startswith('MemAvailable:')))*1024
            if available<8*2**30:raise RuntimeError('RAM reserve below 8 GiB')
        assert step%self.stride==0 and (self.last_step is None or step-self.last_step==self.stride)
        assert rgb.dtype==np.uint8 and rgb.ndim==3 and rgb.shape[-1]==3 and depth.shape==rgb.shape[:2]
        arrays=[np.asarray(x) for x in [q,qd,previous_target,target]]
        assert all(x.shape==(13,) and np.isfinite(x).all() for x in arrays)
        q,qd,previous_target,target=arrays
        assert self.previous is None or np.allclose(previous_target,self.previous,atol=1e-7,rtol=0)
        action=target-previous_target
        assert np.all(np.abs(action)<=np.array([.04]*7+[.02]*6)+1e-6)
        valid=np.isfinite(depth)&(depth>0)&(depth<3)
        dest=self.path/f'{self.count:06d}.npz';tmp=dest.with_suffix('.tmp')
        with tmp.open('wb') as f:
            np.savez_compressed(f,step=np.int64(step),sim_s=step/self.hz,phase=np.array(phase),rgb=rgb,depth=depth,
                                depth_valid=valid,q=q,qd=qd,previous_target=previous_target,target=target,action=action)
        os.replace(tmp,dest)
        self.previous=target.copy();self.last_step=step;self.count+=1
        self.meta['count']=self.count;atomic_json(self.path/'metadata.json',self.meta)
    def finish(self,success,reason=None):
        self.meta.update(complete=True,success=bool(success),reason=reason,count=self.count)
        atomic_json(self.path/'metadata.json',self.meta)
