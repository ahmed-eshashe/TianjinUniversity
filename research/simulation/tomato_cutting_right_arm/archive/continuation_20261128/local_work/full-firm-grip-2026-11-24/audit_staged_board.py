from recruitment_screen import *
p=json.loads((P/'staged_palm_preflight_v2.json').read_text());assert p['complete'];bounds=np.array(json.loads((W/'scene_config.json').read_text())['board_world_bounds']);verts=np.concatenate(m.handle+m.blade);rows=[]
for r in p['samples']:
 K=np.array(r['candidate']['cutting_pose']);v=verts@K[:3,:3].T+K[:3,3];low=v[v[:,2]<=v[:,2].min()+1e-7];margin=float(min((low[:,:2]-bounds[0,:2]).min(),(bounds[1,:2]-low[:,:2]).min()));rows.append(dict(index=r['index'],minimum_board_xy_margin_m=margin,passed=margin>.001))
report=dict(passed=all(r['passed'] for r in rows),samples=rows);(P/'staged_board_footprint_v2.json').write_text(json.dumps(report,indent=2));print(report['passed'],min(r['minimum_board_xy_margin_m'] for r in rows))
