"""Offline USD/IK screen, no SimulationApp or physics stepping."""
from pathlib import Path
import hashlib,json
O=Path(__file__).resolve().parent
E=Path('/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_qualification_20261115_v53')
W=E.parent/'vision_knife_pickup_guarded_approach_20261115_v52'
s=(E/'prepare_known_evaluation.py').read_text()
s=s.replace("OUT=Path(__file__).resolve().parent;W=OUT.parent/'vision_knife_pickup_guarded_approach_20261115_v52'",f"OUT=Path({str(O)!r});W=Path({str(W)!r})")
s=s.replace('2026111520','2026111801').replace('accepted==2','accepted==1').replace("split='test'","split='development_pilot'").replace("guarded_test_","recording_pilot_")
s=s.replace("partition='Fresh prospective placements; native actor frozen before execution; no native outcomes or test images used in geometric selection.'","partition='Development recording pilot only; no native execution; not independent final evaluation.'")
# Expand prior exclusions to actual historical configurations, not just named manifests.
needle="assets={'short':"
extra="""for directory in W.parent.glob('vision_knife_pickup*'):
 for cf in directory.glob('datasets/**/configuration.json'):
  try:
   a=json.loads(cf.read_text()).get('args',{});scene=str(a.get('scene',''))
   family='short' if 'short_blade' in scene else 'wide' if 'wide_handle' in scene else 'medium' if 'medium_original' in scene else None
   if family and all(k in a for k in ['dx','dy','yaw_deg']):prior.append(dict(family=family,rest_roll_deg=a.get('rest_roll_deg',0),**{k:a[k] for k in ['dx','dy','yaw_deg']}))
  except (ValueError,KeyError):pass
"""
s=s.replace(needle,extra+needle)
(O/'EVALUATION_PLAN.json').write_bytes((E/'EVALUATION_PLAN.json').read_bytes())
(O/'screen_source.py').write_text(s)
exec(compile(s,str(O/'screen_source.py'),'exec'),{'__name__':'__main__','__file__':str(O/'screen_source.py')})
