# Requirements before extending the native entry test

The full route is offline-only. Native entry 12 is still being evaluated. No training or demonstration collection is authorized.

- Preserve the original controller files, physics, motor/force limits, support-loss timer, tracking/velocity stops, and recorded outputs.
- The current entry controller requests at least 0.75 N modeled board support and qualifies advance/hold above 0.65 N measured support. The full offline route currently uses a 0.30 N board minimum. Do not assume the full route passes the entry controller's stronger board-support objective; audit it explicitly before extension.
- Use measured ending poses and the previous applied commands for a continuous extension. Retain or explicitly absorb the bounded wrist correction and arm command offset without a handover jump.
- Force allocation must honor the actual absolute command caps used by execution: thumb 0.315 rad; index/middle min(1.45 rad, nominal grasp target + configured 0.1 rad extra flex). A measured-contact root is not permission to recenter the extra-flex cap. The existing offline allocations are exact for their candidate poses; dynamic extension needs the nominal caps passed explicitly.
- Pinky baseline preload plus later nominal targets can exceed the existing joint upper limit. A full-path launcher must bound the applied pinky command within the unchanged joint range and recheck the resulting loaded geometry; do not increase the joint limit. Current entry targets do not reach that issue.
- Verify all four contact closing directions before reusing the current feedback signs. The complete v4 midpoint/direction audit is running.
- Full-route target minima are 0.6 N for thumb/index/ring; middle is 0.6 N except the fourth region's 0.5 N. These are planning targets above the unchanged 0.3 N safety threshold. They differ from the current entry's 80%-of-stable-load floors. Any transition of targets requires supported qualification and unchanged slew limits.
- Palm contact, its supported three-second hold, controller handover, original load transfer, lift and retention checks remain unqualified. Latch the original fixed retention reference once; do not recenter it to hide slip.
