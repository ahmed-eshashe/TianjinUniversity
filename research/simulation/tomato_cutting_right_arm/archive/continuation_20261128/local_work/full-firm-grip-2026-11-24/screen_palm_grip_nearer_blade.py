from pathlib import Path
import json
P=Path(__file__).resolve().parent;source=(P/'wrapped_seating_shift12.py').read_text();rows=[]
for shift in [-.01,-.02,-.03,-.04]:
 tag=str(round(-shift*1000));s=source.replace('caps[2:4]=1.43','caps[2:4]=1.43;caps[4:6]=np.minimum(caps[4:6],1.55)').replace("json.loads((P/'wrapped_seating_shift8.json').read_text())[0]", "json.loads((P/'palm_endpoint_lower_curl_repaired.json').read_text())['candidate']").replace('+.004','+'+repr(shift)).replace('X[0,3]+=.004','X[0,3]+='+repr(shift)).replace("(P/'wrapped_seating_shift12.json').write_text", "(P/'palm_nearer_blade_"+tag+"mm.json').write_text")
 ns={'__name__':'offline_palm_nearer_blade','__file__':str(P/'screen_palm_grip_nearer_blade.py')};exec(compile(s,'offline_palm_nearer_blade','exec'),ns);r=ns['results'][0];rows.append(dict(shift_m=shift,candidate=r));(P/'palm_nearer_blade_candidates.json').write_text(json.dumps(dict(samples=rows,scope='Offline contact fit toward handle/blade junction; full geometry/force/native validation pending. No physical changes.'),indent=2))
