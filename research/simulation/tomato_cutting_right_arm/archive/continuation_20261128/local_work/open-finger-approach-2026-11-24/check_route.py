from audit_open_approach import *
import inspect
import offline_grasp_audit as audit
R=B/'pickup-placement-2026-11-22'
source=inspect.getsource(audit.full_robot_self_check).replace("ROOT / 'docs/rl/phase3_physics.json'","W / 'scene_config.json'").replace("if not p.IsA(UsdGeom.Mesh) or not p.HasAPI(UsdPhysics.CollisionAPI): continue", "if str(p.GetPath()).startswith('/dual_ar5_o6/MountedKnife'): continue\n        if not p.IsA(UsdGeom.Mesh) or not p.HasAPI(UsdPhysics.CollisionAPI): continue").replace("v = np.array(UsdGeom.Mesh(p).GetPointsAttr().Get()); v = v @ matrix[:3, :3].T + matrix[:3, 3]\n        geometry.append((path, v, UsdPhysics.MeshCollisionAPI(p).GetApproximationAttr().Get()))", "for cv in cooked[str(p.GetPath())]['convexes']:\n            v=np.array(cv['vertices']);v=v@matrix[:3,:3].T+matrix[:3,3];geometry.append((path,v,'convexHull'))").replace('    overlaps = []; tested = 0','    return geometry,filtered\n    overlaps = []; tested = 0');ns=dict(vars(audit),W=W,cooked={c['path']:c for c in json.loads((R/'full_cooked_geometry_audit/cooked_shapes.json').read_text())});exec(source,ns)
rows=[]
for phase in ['approach','preshape_settle','descend']:
 source_rows=[r for r in trajectory if r['phase']==phase]
 for i in sorted(set(np.linspace(0,len(source_rows)-1,21).astype(int))):
  s=source_rows[i];arm=np.array(s['q'])[ids[:7]];hand=np.array(s['q'])[ids[7:]];hand[4:6]=.1;geom,filtered=ns['full_robot_self_check'](m.stage,m.hand,arm,hand);bad=[]
  for j,(pa,a,_) in enumerate(geom):
   for pb,b,_ in geom[j+1:]:
    if pa==pb or frozenset((pa,pb)) in filtered:continue
    if overlap_radius(a,b)>1e-6:bad.append([pa,pb])
  K=matrix(s['knife_pose']);blade=[v@K[:3,:3].T+K[:3,3] for v in m.blade];handle=[v@K[:3,:3].T+K[:3,3] for v in m.handle];rh=[v for name,v,_ in geom if '/right_rh_' in name];right=[v for name,v,_ in geom if '/right_rh_' in name or '/right_AR5_' in name];bg=min(float(v[:,2].min()-board) for v in right);bl=min(convex_distance(v,b)['distance_m'] for v in rh for b in blade);ov=max(overlap_radius(v,h) for v in rh for h in handle);passed=not bad and bg>0 and bl>.002 and ov<1e-6;rows.append(dict(phase=phase,sim_s=s['sim_s'],passed=bool(passed),board_gap_m=bg,blade_gap_m=bl,handle_overlap_m=ov,self_intersections=bad));print(phase,s['sim_s'],passed,bg,flush=True)
(P/'open_route_screen.json').write_text(json.dumps(dict(passed=all(x['passed'] for x in rows),samples=rows,scope='Discrete full-robot cooked geometry using saved arm/other-finger states with ring/little at0.1rad. Native trajectory may differ; runtime guard required. Closure path is separately blocked by board.'),indent=2))
