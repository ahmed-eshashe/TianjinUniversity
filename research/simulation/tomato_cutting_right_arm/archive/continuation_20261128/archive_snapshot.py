from pathlib import Path
import os,json,hashlib,gzip,shutil,collections
REPO=Path('/home/omen/teamwork_projects/tianjin-tomato-sync');PROJECT=REPO/'research/simulation/tomato_cutting_right_arm';OUT=PROJECT/'archive/continuation_20261128';OUT.mkdir(parents=True,exist_ok=True)
LOCAL=Path('/home/omen/Documents/ChatGPT/shahod work');EXP=Path('/home/omen/Documents/Codex/experiments')
roots=[('local_work',LOCAL)]+[('codex_experiments/'+p.name,p) for p in sorted(EXP.iterdir()) if p.is_dir() and ('knife' in p.name or 'grip' in p.name)]+[('continuation_notes',Path('/home/omen/Documents/Codex/2026-11-17/new-chat'))]
skip={'.git','__pycache__','.venv','venv','node_modules','deps','deps13','build','install','cache','.cache','PhysX','sol-handoff-2026-11-28'}
text_ext={'.py','.md','.txt','.json','.jsonl','.yaml','.yml','.sh','.toml','.csv','.log','.html','.svg','.usda','.ini','.cfg','.xml'}
selected_media={'recruitment_final_review.png','sticking_roll_final.png','subset_entry_final.png'}
manifest=[];summaries=[];counts=collections.Counter();copied=0
secret_markers=[b'-----BEGIN PRIVATE KEY-----',b'-----BEGIN OPENSSH PRIVATE KEY-----']
for label,root in roots:
 if not root.exists():continue
 for directory,dirs,files in os.walk(root):
  dirs[:]=sorted(d for d in dirs if d not in skip)
  for name in sorted(files):
   p=Path(directory)/name;rel=p.relative_to(root);s=p.lstat();rec=dict(source=str(p),bytes=s.st_size,snapshot_path=str(Path(label)/rel))
   if p.is_symlink():rec.update(status='local_only',reason='symlink not followed');manifest.append(rec);continue
   is_result=name=='result.json' or name.endswith('_result.json')
   eligible=(p.suffix.lower() in text_ext and (s.st_size<=2*1024**2 or (is_result and s.st_size<=64*1024**2))) or (name in selected_media and s.st_size<=2*1024**2)
   if not eligible:rec.update(status='local_only',reason='large trace/asset/recording or non-source format');manifest.append(rec);counts['local_only']+=1;continue
   data=p.read_bytes();digest=hashlib.sha256(data).hexdigest();rec['source_sha256']=digest
   if any(m in data for m in secret_markers):raise RuntimeError('Credential-like content found: '+str(p))
   existing=PROJECT/'experiments_external'/label.split('/')[-1]/rel if label.startswith('codex_experiments/') else None
   if existing is not None and existing.is_file() and existing.stat().st_size==len(data) and hashlib.sha256(existing.read_bytes()).hexdigest()==digest:
    rec.update(status='already_archived',repository_path=str(existing.relative_to(REPO)));counts['already_archived']+=1
   else:
    dest=OUT/label/rel;compress=p.suffix.lower() in {'.json','.jsonl','.log','.csv','.html','.txt','.usda'} and len(data)>32768
    if compress:dest=dest.with_name(dest.name+'.gz');payload=gzip.compress(data,compresslevel=6,mtime=0)
    else:payload=data
    dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(payload)
    rec.update(status='included',repository_path=str(dest.relative_to(REPO)),encoding='gzip' if compress else 'identity',archive_bytes=len(payload),archive_sha256=hashlib.sha256(payload).hexdigest());copied+=len(payload);counts['included']+=1
   manifest.append(rec)
   if is_result:
    try:
     d=json.loads(data)
     if not isinstance(d,dict):continue
     r=dict(source=str(p),source_sha256=digest,repository_path=rec['repository_path']);r.update({k:d[k] for k in ['passed','success','reason','scope','firm_grip_qualified','training_started'] if k in d and not isinstance(d[k],(list,dict))})
     rows=d.get('samples',[])
     if isinstance(rows,list) and rows and isinstance(rows[-1],dict):
      r['sample_count']=len(rows);r['last_sample']={k:rows[-1][k] for k in ['sim_s','elapsed_s','path_fraction','palm_progress_m','required_palm_progress_m','knife_position_error_m','knife_rotation_error_rad','actual_roll_projection_deg','knife_angle_from_start_deg','board_support_N','loads_N','hold_s'] if k in rows[-1]}
      for k in ['knife_position_error_m','knife_rotation_error_rad','palm_progress_m']:
       vals=[x[k] for x in rows if isinstance(x,dict) and isinstance(x.get(k),(int,float))]
       if vals:r['range_'+k]=[min(vals),max(vals)]
     summaries.append(r)
    except (ValueError,TypeError):pass
 print(label,'files',len(manifest),'stored MB',round(copied/1e6,1),flush=True)
report=dict(snapshot_date='2026-11-28 Asia/Shanghai',policy='Archival copy, not a portable release or a qualification. All project source/docs and text evidence <=2 MiB; complete result JSON <=64 MiB; selected images <=2 MiB. Text >32 KiB losslessly gzip encoded. Previously archived identical experiment files are referenced. Large assets/arrays/recordings/traces remain local and are indexed by absolute path and size. Caches/dependencies excluded; no source data deleted or changed. Historical active/session fields are stale, not authorization. No simulations or training launched for publication.',counts=dict(counts),stored_bytes=copied,files=manifest)
(OUT/'MANIFEST.json').write_text(json.dumps(report,indent=2));(OUT/'RESULTS_INDEX.json').write_text(json.dumps(summaries,indent=2));shutil.copyfile('/tmp/archive_dom_20261128.py',OUT/'archive_snapshot.py')
print('DONE',dict(counts),'MB',copied/1e6,'result summaries',len(summaries),flush=True)
