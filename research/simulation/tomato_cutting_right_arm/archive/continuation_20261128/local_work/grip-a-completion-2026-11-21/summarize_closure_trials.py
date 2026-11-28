from pathlib import Path
import json,math
R=Path(__file__).resolve().parent
names=['cage_power_closure_18','cage_power_closure_19','cage_yaw_closure_20','cage_balanced_closure_21']
rows=[]
for name in names:
 f=R/name/'result.json'
 if not f.exists():continue
 x=json.loads(f.read_text());g=R/(name+'_geometry_diagnostics.json');d=json.loads(g.read_text())['rows'] if g.exists() else []
 rows.append(dict(name=name,passed=x['passed'],sim_s=x['sim_s'],reason=x['reason'],peak_contact_load_N=x['max_contact_load_N'],max_acquisition_displacement_mm=1000*x['max_acquisition_displacement_m'],max_acquisition_rotation_deg=math.degrees(x['max_acquisition_rotation_rad']),last_sampled_palm_gap_mm=1000*d[-1]['palm_gap_m'] if d else None,final_hold_s=x.get('metrics',{}).get('hold_s',0),mean_loads=x.get('mean_loads'),result=str(f)))
(R/'CLOSURE_TRIALS.json').write_text(json.dumps(dict(scope='Initialized cage closure diagnostics, not pickups or demonstrations.',training=False,demonstration_collection=False,trials=rows),indent=2))
lines=['# Cage-to-palm closure diagnostics','', 'The network check on 21 November returned HTTP 200 from GitHub. Work resumed in this isolated folder. No baseline controller, physics or actuator limits were changed. No demonstration collection or training ran.','', 'Test 18 applied a new closure-speed envelope during startup and stopped before closure. Test 19 uses the previously validated cage retention limits during its 3.5 s settling phase, then applies the unchanged closure envelope. Test 20 adds slow thumb yaw. Test 21 balances finger closure rates and lowers selected soft force caps. Every test retains the original native safety observer. Earlier failures remain failures.','', '| Test | Pass | Sim seconds | Peak contact load N | Final sampled palm gap mm | Final natural hold s |','|---|---|---:|---:|---:|---:|']
for r in rows:
 gap='—' if r['last_sampled_palm_gap_mm'] is None else f"{r['last_sampled_palm_gap_mm']:.2f}"
 lines += [f"| {r['name']} | {r['passed']} | {r['sim_s']:.3f} | {r['peak_contact_load_N']:.2f} | {gap} | {r['final_hold_s']:.2f} |"]
lines+=['','## Stops and interpretation','']
for r in rows:lines += [f"- **{r['name']}**: {r['reason']}"]
lines+=['','Displacement during closure is intentional acquisition motion and uses a different reference contract from the final stationary hold. A zero final-hold displacement in a failed acquisition is not a passing hold. Peak loads are the original fixed-window contact metric, not calibrated instantaneous forces.','', 'The prior initialized natural wrap and four-direction proxy-load successes remain useful terminal targets. They do not demonstrate pickup-to-wrap acquisition. The unresolved requirement is to seat the handle against the palm while retaining opposing contacts, then prove a stationary hold and integrate it with pickup from the board.','']
(R/'CLOSURE_TRIALS.md').write_text('\n'.join(lines))
print(json.dumps(rows,indent=2))
