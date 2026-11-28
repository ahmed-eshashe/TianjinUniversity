"""Index preload recovery within the existing command and force envelopes."""
def increment(load,goal,previous_load,strong):
 if load<goal-.025 and (strong or load<.4):return .001 if load<.4 else .0005
 # Avoid continuing to open an index finger whose support is falling rapidly.
 if load>goal+.075 and load>=previous_load-.025:return -.0002
 return 0.
