exec(open('audit_full_cooked_route.py').read().split(';p=json.loads')[0])
source=source.replace('    overlaps = []; tested = 0','    return geometry\n    overlaps = []; tested = 0');exec(source,ns)
p=json.loads((R/'gravity_wrist_clear_transfer_13.json').read_text());K=np.array(json.loads((R/'gravity_wrist_clear_transfer_reach.json').read_text())['knife_pose']);knife=[v@K[:3,:3].T+K[:3,3] for v in m.handle+m.blade];rows=[]
for i,q in enumerate(p['route_geometries']):
 geom=ns['full_robot_self_check'](m.stage,m.hand,q[:7],q[7:]);bad=[];z=[]
 for body,v,approx in geom:
  if '/right_AR5_' in body and body.rsplit('/',1)[-1].endswith(tuple('link'+str(k) for k in range(1,8))) or '/right_rh_' in body:z.append(float(v[:,2].min()))
  if '/right_rh_' in body:continue
  overlap=max(audit.overlap_radius(v,kv) for kv in knife)
  if overlap>1e-6:bad.append(dict(body=body,overlap_m=overlap))
 rows.append(dict(node=i,min_moving_right_world_z_m=min(z),knife_nonhand_intersections=bad))
report=dict(rows=rows,passed=all(not x['knife_nonhand_intersections'] and x['min_moving_right_world_z_m']>.005 for x in rows));(R/'gravity_wrist_clear_environment_audit.json').write_text(json.dumps(report,indent=2));print('passed',report['passed'],'min z',min(x['min_moving_right_world_z_m'] for x in rows),[x for x in rows if x['knife_nonhand_intersections']])
