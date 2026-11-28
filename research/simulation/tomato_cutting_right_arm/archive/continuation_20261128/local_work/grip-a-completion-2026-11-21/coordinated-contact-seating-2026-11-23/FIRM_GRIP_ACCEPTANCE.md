# Firm grip qualification

The current trials are contact-controller development, not learning or demonstration collection. Original baseline files, physics configuration, force limits, support-loss timers, joint limits, speed limits and tracking stops remain frozen.

A commanded palm approach or an offline pose is not evidence of a firm grip. The native simulation must establish measurable palm contact while thumb, index, middle and ring retain support. The existing four-finger threshold remains greater than 0.3 N, with thumb/index opposed normals. Palm contact must persist through a supported three-second stationary hold, with a target of at least 0.3 N and the existing 4 N palm cap. This additional qualification target does not relax any existing stop.

Before a lifting test, verify the actual final arm/hand/knife geometry, board/blade/self clearances and loaded commands. Set the lifting trajectory's starting hand pose from that final measured grip. The original acquisition contact pose is no longer a valid lifting origin after palm seating.

For load transfer, latch the original fixed hand/knife retention reference once before movement. Do not recenter it to hide subsequent slip. Preserve the original support-transfer test: 12 mm commanded initial rise, at least 6 mm actual handle rise, opposed contact and board support below 75% of the transfer's initial support. Preserve the configured 80 mm lift over 5 seconds and the original stationary hold acceptance of at least 3 seconds within the configured 6-second hold window. An isolated continuation must additionally monitor continued palm and four-finger support throughout.

Before any such lift, qualify the controller handover on the board. The seating controller's targets must not jump or silently revert to the earlier fingertip grasp. These checks are not yet implemented or authorized as successful by any completed result.

A passing lift/hold establishes a simulated retained grasp, not cutting performance. Cutting-load validation and repeatability remain separate evidence. No training starts without a subsequent explicit user instruction.
