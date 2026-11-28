# Ring support stability — 22 November 2026

Preserve baseline, prior outputs, physics, physical joint/effort limits, original 50 N force guard, ring4 N soft unloading trigger, 0.3 N support threshold, >0.2 s support-loss stop, original10 mm/15deg retention and continuation velocity guards. No demonstrations or training.

52: original closer pickup (51 placement), ring desired band0.50–0.65 N instead of0.35–0.40, same operational target lower bound contact_q−0.025 rad, six-second support qualification. FAILED at12.792 s continuation: ring support lost>0.2 s, longest hold1.45 s. Original contacts retained. Pickup state exactly matches51.

53: same band and six-second hold, additional0.003 rad opening preload allowance after contact. Operational virtual-target floor becomes contact_q−0.028 rad; this is an explicit calibration-range change, not a physical joint-limit or safety-threshold change. Fixed-actual-position extra spring torque would be0.009 Nm, below unchanged0.3 Nm physical effort cap. Offline screened; also gates the target path from the live pre-recruitment state. No initial blind approach changes.

If53 passes, repeat the exact control behavior with a twelve-second support hold in a separate54 run. This is needed to observe support beyond the prior delayed failure, not evidence of generalisation across objects or poses. If a guard fails, retain failure and diagnose; never relax a guard or relabel a failure.
