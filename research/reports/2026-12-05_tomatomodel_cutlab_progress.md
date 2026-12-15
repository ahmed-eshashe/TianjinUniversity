# TomatoModel and CutLab progress

5 December 2026 · Asia/Shanghai

[Open the experiment and figure index](cutlab_experiments.md).

**CutLab has progressed from an elastic cube to a standalone moving-blade prototype.** The current component suite passes **195 tests**. The saved prescribed-cut study covers **26 cases**, including six full-separation controls. The moving-blade comparison completed **22 paired cases at 216 points**, and the finer 1,728-point tests exposed a reproducible blade-contact failure. The uncut reference still needs matched-probe refinement. The next cutting experiment is a geometry-only comparison of the rectangular and proposed beveled blade. [Evidence and definitions](assets/2026-12-05_tomatomodel_cutlab/README.md) · [Current checkpoint](../../research_state/cutlab_checkpoint.yaml)

## What we built

| Stage | What works in the current scope | What the paper still needs |
| --- | --- | --- |
| M0 · Foundations | Fixed reference-grid stencils, mass and momentum transfer, and scoped CPU/Warp stencil checks. | Carry these checks forward into each new solver path. |
| M1 · Uncut elasticity | Fixed-corotated and Neo-Hookean stress, PIC/FLIP, MUSL, gravity, a roller support, and a deformation-dependent step bound. Three 3D runs reach 0.25 s. The 27,000-point β = 0.99 trace was about 7.5 mm RMS from the digitized published linear trace. | Match the measured location, refine time and grid, and account for shape, momentum and energy. [Figure 11 comparison](2026-12-03_cutlab_3d_benchmark_comparison.md) |
| M2 · Prescribed separation | A particle remembers its assigned side. Compatible groups share grid calculations, and conflicting groups keep independent momentum. The same rule applies when transferring velocity back to the grid for deformation. | Quantify the intact bridge and any indirect coupling across cuts. The current experiments establish scoped separation behavior for prescribed labels. |
| M3 · Moving blade | A finite swept band assigns persistent side labels. A rectangular collider supplies the contact point, normal and gap. A work threshold regulates positive impulse along the blade’s advance and the solver reports the opposite reaction force and torque. | Resolve the finer-grid instability, compare forces on a shared time grid, and validate physical incision and independent motion after withdrawal. |
| M4–M7 · Contact to robot integration | The prescribed-tool path already computes a reaction wrench, meaning a force and torque together. | Verify material recontact and friction, a dynamically responsive tool, repeated cuts and reset, tomato calibration, and the two-way robot interface. |

The moving-blade code follows the layout of BladeMaster v2, with local numerical choices. The board and blade supply normal impulses in the standalone experiments. The knife follows a prescribed trajectory. Reaction measurements are calculated from the **applied** impulse after resistance is handled. Applying that reaction back to an articulated knife and giving cut faces physical recontact are separate milestones. [BladeMaster v2, §§III-C–E](https://arxiv.org/html/2609.27342v2#S3)

## What the prescribed cuts taught us

In the 60 mm cube, we give the left side a small impulse and watch the right side. An intact bridge lets the impulse reach the right side. A full split with no recontact should leave it still. The table compares peak right-side momentum as a fraction of the applied impulse for the same 216-point opening case with a 100 µs step. The peak is measured during the 60 ms window.

| Prescribed cut | Peak transfer to right side |
| --- | ---: |
| Intact | 74.95% |
| Half-depth split | 73.78% |
| Full split | 0% |

The six full-split opening, shear and localized-load controls all recorded zero right-side motion. Partial-cut cases still transmitted momentum and developed stress in the intact material. The half-depth opening case’s right-side centre-of-mass trajectory differed by **0.119 mm RMS** between 216 and 1,728 points and by **0.050 mm RMS** between 1,728 and 5,832 points at the same 50 µs step. The 73.78% is a fixture result. This observable depends on the load, step size, resolution and elastic waves in the cube. The source also warns that unassigned points can indirectly connect opposite cut sides. [M2 results](assets/2026-12-05_tomatomodel_cutlab/m2_validation.csv) · [Motion histories](assets/2026-12-05_tomatomodel_cutlab/m2_histories.csv) · [BladeMaster v2, §III-D](https://arxiv.org/html/2609.27342v2#S3.SS4)

## What the moving-blade tests taught us

The work threshold tells the solver when a point has received enough simulated cutting work. The existing **full-step** mode applies all of the positive advance impulse on the step that crosses the threshold. The experimental **capped** mode applies only the share required to reach that threshold and retains the transverse component. Both modes release positive advance resistance for completed points that are in the front band. The cap is a local numerical variant, and the default remains full-step in the inspected code. [BladeMaster v2, §III-C Eq. 5](https://arxiv.org/html/2609.27342v2#S3.SS3)

The capped mode reduced excess directional work to roundoff in the **22 completed pairs**. In the no-contact and no-crossing controls the recorded pair differences were zero. In the sharpness-0.2, 100 µs case the two modes disagreed on **11.11% of final labels** and had about **19.93 mm RMS** difference in final particle position, even though their reported 1 ms peak forces matched. A force peak and a correctly clipped work total can coexist with different material trajectories. The 1 ms and 5 ms averages in the driver preserve the sum of impulses across the averaging intervals. [Paired comparisons](assets/2026-12-05_tomatomodel_cutlab/README.md#moving-blade-pairs)

### Where the finer case stops

For the rectangular blade at **1,728 points**, both modes reached a nonpositive stored deformation determinant, $J=\det F$, with 50 µs and 25 µs steps. $J$ is the signed local volume ratio stored by the solver. A nonpositive value triggers the invalid-state stop. A gravity-enabled diagnostic also failed. The stronger-damping case with β = 0.9 finished its commanded motion with zero particles reaching the work threshold. That case shows a change in behavior under damping, with physical incision still open. [Failure records](assets/2026-12-05_tomatomodel_cutlab/m3_failure_summary.csv) · [Damping control](assets/2026-12-05_tomatomodel_cutlab/m312b/onset_damping_control.csv)

| Rectangular-blade diagnostic at 50 µs | Mode | Stop time | Minimum stored $J$ | Invalid particles |
| --- | --- | ---: | ---: | ---: |
| Original rule | Full-step | 102.60 ms | −0.00737 | 4 |
| Original rule | Capped | 109.25 ms | −0.02023 | 4 |
| Extended release at the leading face | Full-step | 101.95 ms | −0.03144 | 4 |
| Extended release at the leading face | Capped | 101.90 ms | −0.02701 | 4 |

In the original runs, the selected particle already had full work progress when its centre crossed behind the blade edge. The nearest contact normal still pointed down. The applied impulse per unit mass jumped from zero to **59.18 m/s** in full-step and **57.75 m/s** in capped mode, before the grid redistributed the impulse. The temporary leading-face extension removed that downward jump. A large sideways correction followed, peak particle-centre penetration rose to about **0.53 mm** in both modes, and both runs stopped. The chat records the extension as rejected. This diagnosis applies to the saved CutLab fixture. [Event windows](assets/2026-12-05_tomatomodel_cutlab/m3_contact_spikes.csv) · [Failure summary](assets/2026-12-05_tomatomodel_cutlab/m3_failure_summary.csv)

## What comes next

1. **Test the bevel as a geometry change.** The development chat proposes a separate tapered collider with inclined faces that could direct contact sideways earlier. The bevel remains a proposal at this checkpoint. Compare rectangular and beveled geometry with the same clock, material, work law and release rule. Check the closest point, normal and gap on the edge, faces and end caps before repeating the failing pair. Track overlap, force and torque by time interval, work, state validity and separation after withdrawal.
2. **Finish the elastic reference in parallel with the diagnosis.** Save the corner estimate and nearest particle in the same M1 run and compare supported-body deformation on a shared clock. Use the current open checks as the reference for numerical and material claims. [3D benchmark comparison](2026-12-03_cutlab_3d_benchmark_comparison.md)
3. **Carry the verified cut into the standalone tomato and robot stages.** First check recontact and a responsive tool. Then test repeated cutting and reset, move to tomato geometry and material calibration, and measure the full robot loop on the laptop. Paper 1 asks whether validated cutting mechanics make learning practical on a single 8 GB laptop GPU. That is the proposed benchmark. The supporting evidence will be force and separation checks, complete-loop time and memory, and repeated policy evaluation. [Current checkpoint](../../research_state/cutlab_checkpoint.yaml)

The review reconciles the technical tomatoModel chats, the earlier Codex evidence record, the local CutLab files, and the published method. A fresh component check and the saved-data audit are reported here. The evidence manifest identifies original run files and the copied tables. [Component receipt](assets/2026-12-05_tomatomodel_cutlab/component_tests.json) · [Audit manifest](assets/2026-12-05_tomatomodel_cutlab/evidence.json)
