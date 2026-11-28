from contact_control import *
import sys
run=P/sys.argv[1];rows=[json.loads(x) for x in (run/'force_response_vectors.jsonl').read_text().splitlines()];verts=np.concatenate(m.handle+m.blade);result=[]
for row in rows:
 K=matrix(row['knife_pose']);world=verts@K[:3,:3].T+K[:3,3];lowest=world[world[:,2]<=world[:,2].min()+1e-7];active=[c for c in row['board_contacts'] if c['force_N']>1e-6];total=sum(c['force_N'] for c in active)
 if not total:continue
 cop=sum(c['force_N']*np.array(c['point_m']) for c in active)/total;lo=lowest[:,:2].min(axis=0);hi=lowest[:,:2].max(axis=0);outside=np.maximum(lo-cop[:2],0)+np.minimum(hi-cop[:2],0);distance=float(np.linalg.norm(outside));result.append(dict(sim_s=row['sim_s'],normal_load_N=total,center_of_pressure_world_m=cop.tolist(),lowest_vertex_count=len(lowest),minimum_xy_distance_from_lowest_vertices_bbox_m=distance,minimum_board_moment_discrepancy_Nm=distance*total))
report=dict(samples=result,median_minimum_moment_discrepancy_Nm=float(np.median([r['minimum_board_moment_discrepancy_Nm'] for r in result])),max_minimum_moment_discrepancy_Nm=max(r['minimum_board_moment_discrepancy_Nm'] for r in result),scope='Conservative board-normal moment discrepancy: distance from measured center of pressure to bounding box containing old support vertices times total normal load. Vertical-normal approximation; not a full force/torque accounting or controller guarantee.');(P/(run.name+'_board_moment_span.json')).write_text(json.dumps(report,indent=2));print(json.dumps({k:v for k,v in report.items() if k!='samples'},indent=2))
