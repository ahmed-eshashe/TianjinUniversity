# Terminal grip readiness — offline evidence only

The planned final palm-contact pose has a feasible static gravity-support allocation within the existing force and command limits. Its loaded command passes the existing blade, board, self-clearance and joint-limit checks. This is not a native grip or lift result.

| Contact | Model normal force (N) | Existing safety cap (N) |
|---|---:|---:|
| Palm | 0.576 | 4.0 |
| Thumb | 2.377 | 8.0 |
| Index | 1.090 | 4.0 |
| Middle | 0.500 | 4.0 |
| Ring | 0.600 | 4.0 |
| Little | 0.000 | 4.0 |

Independent LP checks at this endpoint agree with and without presolve, with equilibrium residual below 2e-15 and no inequality violation. These are numerical constraint checks, not a bound on real simulation error. The model chooses tangential forces; the controller does not independently command them. Native force measurements must therefore establish actual support.

Many intermediate poses cannot support gravity without the board under the current command limits. The original palm-before-lift sequence remains in place. No lift-before-seating change was made or authorized by this diagnostic.

Required native evidence remains: reach the palm while retaining four supporting fingers; sustain palm >=0.3N and four-finger support for3s; validate a continuous controller handover; execute the original support-transfer and80mm lift/hold checks. None of those palm/lift checks has qualified yet.

Sources: terminal_air_command_audit.json, air_solver_diagnosis.json, air_force_only_audit.json, air_force_safety_caps_audit.json.
