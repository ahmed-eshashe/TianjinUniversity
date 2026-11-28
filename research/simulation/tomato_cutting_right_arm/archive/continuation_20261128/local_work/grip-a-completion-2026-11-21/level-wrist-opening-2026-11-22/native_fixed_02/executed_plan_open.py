from search_fixed_rotation import *
def plan(state,ids):
 base=start_candidate(state,ids);q=np.array(base['joint_rad']);seed=np.array(state['q'])[ids[:7]];rows=[]
 for fraction in np.linspace(0,1,9):
  ring=(1-fraction)*q[4]+fraction*np.deg2rad(68);pinky=(1-fraction)*q[5]+fraction*np.deg2rad(80)
  c,fitinfo=fit(base,ring,pinky);r=validate(c,seed);r.update(fraction=float(fraction),fit=fitinfo);rows.append(r);print('OPEN_PLAN',fraction,r['passed'],flush=True)
  if not r['passed']:break
  seed=r['audit']['arm_q']
 return dict(passed=len(rows)==9 and all(x['passed'] for x in rows),samples=rows,ring_goal_deg=68,pinky_goal_deg=80)
if __name__=='__main__':
 state=json.loads((N/'orientation_result.json').read_text())['last'];ids=json.loads((N/'joint_names.json').read_text())['actor_indices'];r=plan(state,ids);(P/'sampled_fixed_rotation_path.json').write_text(json.dumps(r,indent=2))
