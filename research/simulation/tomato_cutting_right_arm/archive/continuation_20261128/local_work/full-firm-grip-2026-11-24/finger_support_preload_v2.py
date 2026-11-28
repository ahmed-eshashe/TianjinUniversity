"""Bounded index/middle force correction, preserving fast support recovery."""
def increment(load,goal,previous_load,strong):
 if load<goal-.025 and (strong or load<.4):return .001 if load<.4 else .0005
 if load>goal+.075 and load>=previous_load-.025:
  return -.0005 if strong and load>goal+.15 else -.0002
 return 0.
