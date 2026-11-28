# Resume — ring support stabilised locally

Read RING_SUPPORT_REPORT.md and closer_ring_repeat_54_validation.json.

Successful isolated prefix: original pickup sequence at closer placement51 -> live ring recruitment -> final12-second thumb/index/middle/ring support, run54 closer_ring_repeat_54. Run53 passed6 seconds first. Run54 recorded pickup state exactly matches previous failing51/52. Early short ring dips occur during settling; final12s are continuous. No original supporting-contact loss. Ring final0.377 N, minimum in final12s0.319 N. Palm unloaded; gap36.613 mm. No cutting-load or full pickup-to-palm qualification.

Correction: desired ring band0.50–0.65 N and an extra0.003 rad opening-preload allowance after contact. Target floor is contact_q−0.028 (previous−0.025). Physical limits/gains/physics and all force, velocity, support-loss and retention safety stops unchanged. Original required3s hold strengthened to6/12s. 54 uses35s observation instead of25s only to allow longer qualification; >0.2s loss stop remains. Run52 with band change alone failed and is preserved.

Tools: native_ring_repeat_54.py, ring_repeat_hook_54.py, preload_geometry.py, unchanged copied placement_hook_51.py and placement_route_audit_51.json. Save future work under new names/output tags; never overwrite these files or baseline. Original result.json is pickup-only; bridge_result.json is continuation. Runtime-target geometry is checked from the actual pickup before recruitment.

Next: further isolated initial placement or supported palm approach compatible with unchanged10mm/15deg reference. Earlier cold palm target remains unqualified/outside prior retention envelope. Do not reset/recenter reference, teleport knife, release supporting fingers, or treat this as palm contact. No training or demonstration collection. All native runs finished; one native simulation at a time.
