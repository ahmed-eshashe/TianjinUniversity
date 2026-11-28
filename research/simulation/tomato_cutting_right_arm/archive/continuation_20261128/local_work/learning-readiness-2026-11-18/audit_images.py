from pathlib import Path
import json,numpy as np
root=Path(__file__).resolve().parent
rows=json.loads((root/'data_inventory.json').read_text())
for row in rows:
 with np.load(row['path'],allow_pickle=False) as d:
  rgb=d['rgb'];dep=d['depth'];idx=np.unique(np.linspace(0,len(rgb)-1,5,dtype=int));x=rgb[idx];z=dep[idx];valid=np.isfinite(z)&(z>0)&(z<3)
  row['sampled_image_check']={'indices':idx.tolist(),'rgb_min':int(x.min()),'rgb_max':int(x.max()),'rgb_std_per_frame':x.reshape(len(idx),-1).std(1).tolist(),'valid_depth_fraction_per_frame':valid.reshape(len(idx),-1).mean(1).tolist(),'scope':'Five sampled frames; not exhaustive image validity or freshness verification.'}
  del rgb,dep
(root/'data_inventory.json').write_text(json.dumps(rows,indent=2))
print('Image sample audit complete',len(rows))
print('Representative arrays',rows[2]['arrays'])
print('Metadata successes',sum(r.get('demonstration_metadata.json',{}).get('success',False) for r in rows))
print('Successful samples',sum(r['count'] for r in rows if r.get('result.json',{}).get('success')))
