import json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parent;P=R.parent/'demonstration-pilot-run-2026-11-18';changed=[];h=json.loads((R.parent/'recording-finalization-v2-2026-11-18/historical_hashes_before.json').read_text())
for name,digest in h.items():
 if hashlib.sha256(Path(name).read_bytes()).hexdigest()!=digest:changed.append(name)
count=0
for manifest in P.glob('*/recording/completion_manifest.json'):
 for frame in json.loads(manifest.read_text())['frames']:
  f=manifest.parent/frame['file'];count+=1
  if hashlib.sha256(f.read_bytes()).hexdigest()!=frame['sha256']:changed.append(str(f))
a=json.loads((P/'pilot_artifact_hashes.json').read_text())
for name,digest in a.items():
 if hashlib.sha256((P/name).read_bytes()).hexdigest()!=digest:changed.append(str(P/name))
out=dict(historical_files_verified=len(h),pilot_frames_verified=count,pilot_artifacts_verified=len(a),changed_files=changed);(R/'recording_preservation.json').write_text(json.dumps(out,indent=2));print(out)
