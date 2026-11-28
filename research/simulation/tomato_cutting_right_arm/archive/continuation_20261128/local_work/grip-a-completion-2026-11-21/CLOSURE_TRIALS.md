# Cage-to-palm closure diagnostics

The network check on 21 November returned HTTP 200 from GitHub. Work resumed in this isolated folder. No baseline controller, physics or actuator limits were changed. No demonstration collection or training ran.

Test 18 applied a new closure-speed envelope during startup and stopped before closure. Test 19 uses the previously validated cage retention limits during its 3.5 s settling phase, then applies the unchanged closure envelope. Test 20 adds slow thumb yaw. Test 21 balances finger closure rates and lowers selected soft force caps. Every test retains the original native safety observer. Earlier failures remain failures.

| Test | Pass | Sim seconds | Peak contact load N | Final sampled palm gap mm | Final natural hold s |
|---|---|---:|---:|---:|---:|
| cage_power_closure_18 | False | 0.081 | 4.67 | — | 0.00 |
| cage_power_closure_19 | False | 7.357 | 13.34 | 27.34 | 0.00 |
| cage_yaw_closure_20 | False | 8.550 | 13.84 | 30.91 | 0.00 |
| cage_balanced_closure_21 | False | 7.584 | 13.12 | 15.92 | 0.00 |

## Stops and interpretation

- **cage_power_closure_18**: ValueError(('Controlled closure envelope exceeded', 0.0006379110698231452, 0.01899297113051326, [-0.0024604136124253273, 0.006523871328681707, -0.01694771833717823, 0.7141468524932861, -0.7675781846046448, -0.015606355853378773]))
- **cage_power_closure_19**: ValueError(('Controlled closure envelope exceeded', 0.02002100423425497, 0.307828485562762, [0.007862534373998642, 0.006788473576307297, -0.028757240623235703, 0.03167952224612236, 1.106557011604309, 0.22387003898620605]))
- **cage_yaw_closure_20**: ValueError('Opposing three-finger support absent for >0.2 s')
- **cage_balanced_closure_21**: ValueError(('Controlled closure envelope exceeded', 0.035521106134625315, 0.6033966896051088, [0.008207404986023903, 0.004918466322124004, -0.014127673581242561, 0.17806939780712128, 0.9454572200775146, 0.38510555028915405]))

Displacement during closure is intentional acquisition motion and uses a different reference contract from the final stationary hold. A zero final-hold displacement in a failed acquisition is not a passing hold. Peak loads are the original fixed-window contact metric, not calibrated instantaneous forces.

The prior initialized natural wrap and four-direction proxy-load successes remain useful terminal targets. They do not demonstrate pickup-to-wrap acquisition. The unresolved requirement is to seat the handle against the palm while retaining opposing contacts, then prove a stationary hold and integrate it with pickup from the board.
