from screen import *
plan=json.loads((P/'path_preflight.json').read_text());H=np.array(plan['raised_hand_world']);rel=np.linalg.inv(K)@H;end=np.array(plan['contact_hand_q']);rows=[]
for extra in np.arange(0,.016001,.001):
 q=end.copy();q[4:6]+=extra;world=m.world(rel[:3,:3],rel[:3,3],q);bad=[]
 for a,vs in world.items():
  if not any(d in a for d in ['ring','pinky']):continue
  digit='ring' if 'ring' in a else 'pinky'
  for b,bs in world.items():
   if digit in b or b=='right_rh_hand_base_link':continue
   if max(overlap_radius(v,w) for v in vs for w in bs)>1e-6:bad.append([a,b])
 bg=min(float((v@K[:3,:3].T+K[:3,3])[:,2].min()-board) for vs in world.values() for v in vs);bl=min(convex_distance(v,h)['distance_m'] for vs in world.values() for v in vs for h in m.blade);rows.append(dict(extra_rad=float(extra),board_gap_m=bg,blade_gap_m=bl,cross_digit_intersections=bad,passed=bool(bg>.003 and bl>.002 and not bad and np.all(q[4:6]<1.45))))
report=dict(passed=all(r['passed'] for r in rows),samples=rows,scope='Virtual loaded-command envelope; intended distal handle contact allowed, as in prior preload geometry checks. No increase to original0.1rad finger-extra-flex,0.3Nm motor effort,4N part-force cap or0.02rad/control command slew. Force monitored in native execution; no force success claimed.');(P/'preload_016_audit.json').write_text(json.dumps(report,indent=2));print('passed',report['passed'])
