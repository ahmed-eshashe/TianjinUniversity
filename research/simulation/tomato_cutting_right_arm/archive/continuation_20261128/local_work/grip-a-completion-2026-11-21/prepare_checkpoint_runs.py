from pathlib import Path
import json,ast
R=Path(__file__).resolve().parent
for original,new,runner,tag in [('contact_seating_loop.txt','contact_seating_checkpoint_loop.txt','native_contact_seating','contact_directed_seating_22b'),('palm_advance_seating_loop.txt','palm_advance_seating_checkpoint_loop.txt','native_palm_advance_seating','palm_advance_seating_23')]:
 s=(R/original).read_text();s=s.replace('    now=step*dt;',"    if step%960==0 and __import__('shutil').disk_usage(out).free<128*1024**2:raise ValueError('Less than 128 MiB free; stopping to preserve results')\n    now=step*dt;")
 s=s.replace("    if step%960==0:print", "    with (out/'diagnostic_progress.jsonl').open('a') as progress_file:progress_file.write(json.dumps(samples[-1])+'\\n')\n    if step%960==0:print")
 s=s.replace("print('PROGRESS',step*dt,displacement,average,metrics,flush=True)","print('PROGRESS',step*dt,displacement,rotation,average,metrics,planner_info,flush=True)")
 s=s.replace(" capture('final');(out/'result.json')", " (out/'result.json')");s=s.replace("print('POWER_CLOSURE_RESULT',passed,reason,flush=True)","print('POWER_CLOSURE_RESULT',passed,reason,flush=True)\n capture('final')");(R/new).write_text(s)
 source=(R/(runner+'.py')).read_text().replace(repr(original),repr(new));needle="sys.argv=[str(actor)]";copycode="""for helper in ['contact_seating_planner.py','cooked_model.py',"""+repr(new)+"]:\n (out/helper).write_bytes((R/helper).read_bytes())\n";source=source.replace(needle,copycode+needle);ast.parse(source);(R/(runner+'_checkpoint.py')).write_text(source)
 if tag.endswith('22b'):
  x=json.loads((R/'contact_directed_seating_22.json').read_text());x['tag']=tag;x['repeat_note']='Repeat of disk-interrupted test 22; same motion and safety limits, diagnostic checkpoints and early low-disk stop added.';(R/(tag+'.json')).write_text(json.dumps(x,indent=2))
