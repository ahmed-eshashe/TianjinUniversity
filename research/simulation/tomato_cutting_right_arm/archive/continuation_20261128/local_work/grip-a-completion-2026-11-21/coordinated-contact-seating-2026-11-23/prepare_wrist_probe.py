from pathlib import Path
import ast,json
P=Path(__file__).resolve().parent
source=(P/'opposition_entry_hook.py').read_text()
needle="    if state=='motion':assert step*dt-segment_start_s<45.,'Checkpoint did not qualify within existing 45s segment bound'"
assert source.count(needle)==1
trigger="""
    if state=='motion' and len(samples)>=100 and all(x['wrist_motion_paused_for_ring_high'] and x['ring_ceiling_active'] for x in samples[-100:]) and max(x['path_fraction'] for x in samples[-100:])-min(x['path_fraction'] for x in samples[-100:])<1e-12:
     (out/'wrist_probe_start.json').write_text(json.dumps(dict(state=last,expected_knife_pose=expectedK.tolist(),translation_correction_m=translation_correction.tolist(),feedforward_rad=ff.tolist(),nominal_hand_rad=hq.tolist(),supported=all(x['four_contact_support'] for x in samples[-100:]),reason='Five-second motion pause at ring ceiling; diagnostic only'),indent=2));reason='Supported stall captured for isolated wrist response diagnostic';break
"""
source=source.replace(needle,needle+trigger)
(P/'wrist_probe_entry_hook.py').write_text(source)
def asserts(s):return [ast.dump(n,include_attributes=False) for n in ast.walk(ast.parse(s)) if isinstance(n,ast.Assert)]
a,b=asserts((P/'opposition_entry_hook.py').read_text()),asserts(source)
assert a==b
(P/'wrist_probe_entry_source_audit.json').write_text(json.dumps(dict(original_assertions_retained=a==b,count=len(a),scope='Added a supported-stall diagnostic handover only; no safety/physics changes, not yet executed'),indent=2))
