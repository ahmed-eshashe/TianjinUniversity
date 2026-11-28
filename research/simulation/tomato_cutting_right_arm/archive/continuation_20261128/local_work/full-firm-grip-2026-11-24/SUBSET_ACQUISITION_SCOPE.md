# Four-finger acquisition diagnostic

This is a new original-start simulation, not a modification of an existing five-finger hold. Ring and little fingers remain open during reach and wrist clearance reposition. Little closes only at the handle, followed by unloaded thumb positioning, thumb contact, middle contact and index contact. Ring remains open and unacquired. Any unexpected ring contact above 0.05 N stops the test. Every acquired contact retains the existing 0.3 N / 0.2 s loss guard.

All original baseline functions, scene parameters, physics, force caps, velocity limits, board force bounds, arm corridor and joint bounds remain unchanged. Final firm-grip qualification still requires palm and ring support; a four-finger hold alone is explicitly insufficient.

The native acquisition has a three-second opposed-support hold criterion. Offline route feasibility is not native qualification. The three-finger sparse route was rejected by the dense audit at beta 0.04. The four-finger route passed 259 dense samples, but was derived from a predicted intermediate pose. A new continuous planner is being checked from a synthetic ring-open original wrist pose; this too must be replanned from the measured native acquisition state before execution.

No training or demonstrations are collected. Native diagnostic traces are saved only for evaluation and reproducibility.
