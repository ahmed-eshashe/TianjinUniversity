from bridge import *
nodes=json.loads((OLD/'assembled_route.json').read_text())['nodes'];seed=nodes[27]['audit']['arm_q'];rows=[];stop=False
for segment in range(27,len(nodes)-1):
 a,b=nodes[segment:segment+2]
 for f in [.25,.5,.75,1.]:
  c=interpolated(a['candidate'],b['candidate'],f);r=validate(c,seed)
  if not r['passed']:c=refit(c);r=validate(c,seed)
  r.update(segment=segment,fraction=f);rows.append(r);print(segment,f,r['passed'],r['audit'].get('actual_palm_gap_m'),flush=True);(P/'tail_results.json').write_text(json.dumps(dict(samples=rows,complete=False),indent=2))
  if not r['passed']:stop=True;break
  seed=r['audit']['arm_q']
 if stop:break
d=json.loads((P/'tail_results.json').read_text());d['complete']=not stop;(P/'tail_results.json').write_text(json.dumps(d,indent=2))
