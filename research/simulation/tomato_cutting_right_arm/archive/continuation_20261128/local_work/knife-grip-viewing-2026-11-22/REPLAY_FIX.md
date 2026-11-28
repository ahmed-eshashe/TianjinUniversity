# Display replay correction

Use view_latest_v2.py. The first viewer updated PhysX joint buffers but did not publish the corresponding USD transforms. In this installed backend, forward() only updates articulation kinematics within the Fabric branch; the actor uses use_fabric=False. Its numerical joint-state check therefore did not establish visible motion.

The corrected viewer loads the original scene read-only and writes recorded world-space body and knife transforms into the anonymous USD session layer. It does not start the physics timeline, step physics, modify the controller, or save the scene. Playback is recorded motion, not a new simulation validation.

Verified distinct open-hand and closed-grip viewport poses, with displayed hand world transforms matching the saved trajectory exactly in display_transform_checks.json. Left the viewer open and restarted playback. Baseline and recorded results remain unchanged. Controls: Play / Pause, Restart, Inward motion, Final grip, time scrubber, speed slider.
