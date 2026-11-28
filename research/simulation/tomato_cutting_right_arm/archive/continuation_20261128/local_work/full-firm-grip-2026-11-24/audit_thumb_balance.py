from recruitment_screen import *
rows=[json.loads(x) for x in (P/sys.argv[1]/'recruitment_progress.jsonl').read_text().splitlines()];out=[]
for row in rows:
 normals={}
 for part in ['thumb','index','middle','ring','pinky']:
  cs=[ct for ct in row.get('contacts',[]) if ct['part']==part];v=sum((np.array(ct['normal'])*ct['force_N'] for ct in cs),np.zeros(3));normals[part]=v/max(np.linalg.norm(v),1e-12)
 if row['loads_N']['thumb']<.05:continue
 n=normals['thumb'];opposition=sum(-float(n@normals[part])*row['loads_N'][part] for part in ['index','middle','ring','pinky']);board_vector=sum((np.array(ct['normal'])*ct['force_N'] for ct in row.get('board_contacts',[])),np.zeros(3));external=board_vector+np.array([0,0,-m.mass*9.81]);desired=opposition+float(n@external);out.append(dict(elapsed_s=row['elapsed_s'],thumb_N=row['loads_N']['thumb'],normal_balance_estimate_N=desired,opposing_projection_N=opposition,knife_drift_m=row['knife_position_error_m']))
(P/('thumb_balance_'+sys.argv[1]+'.json')).write_text(json.dumps(dict(scope='Offline projected-normal diagnostic; tangential hand and board friction not fully measured. Correlation is not causation or a qualified force allocator.',samples=out),indent=2));print(out[0],out[-1])
