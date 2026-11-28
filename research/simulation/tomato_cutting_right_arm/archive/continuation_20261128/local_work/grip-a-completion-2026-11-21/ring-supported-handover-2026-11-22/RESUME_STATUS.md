# Resume state

Finished 22 November 2026. Read REPORT.md and METHOD.md first.

Latest isolated candidate: run_contact.py -> orientation_continuous_hook.py + handover_contact_hook.py + contact_target.py.
Latest native run: native_handover_03. It completed the short path plus 3 s hold with support in all 476 windows; ring minimum 0.335 N. All 476 target checks passed. Command handover continuous and checked arm command held between updates.

Do not confuse palm_result.passed=true with seating qualification: actual inward reduction is only 0.245 mm versus 0.5 mm required; inward_pilot_qualified=false. Final palm gap 36.161 mm, palm force zero. No full palm seating, lift, cutting, demonstrations or training. No native process remains running.

Trial 01 failed its orientation prerequisite. Trial 02 kept ring support but hit tracking stop; its entry hook has a between-update command reset defect. Preserve it as historical evidence, do not select it as the recommended candidate.

Next engineering problem: improve actual handle-to-palm displacement while preserving this support behavior and limiting knife rotation; inspect the endpoint ring-force dip. Keep baseline, physics, safety limits and all old results unchanged; save any next work in a new folder. Training remains blocked. Do not expand to lift or demonstration collection implicitly.
