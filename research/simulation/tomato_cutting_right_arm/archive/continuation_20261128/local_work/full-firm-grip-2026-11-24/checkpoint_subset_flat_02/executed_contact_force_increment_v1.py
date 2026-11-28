"""Proportional preload adjustment; original recovery speeds and caps retained."""
def increment(part,load,goal,previous_load,strong):
 closing_max=.001 if part in ('index','middle','ring') and load<.4 else (.0005 if part in ('index','middle') else (.0004 if part in ('ring','pinky') else .0002))
 if load<goal-.025 and (strong or load<.4):
  if load<.4:return closing_max
  return min(closing_max,.001*(goal-load-.025))
 if load>goal+.075:
  if part in ('index','middle') and load<previous_load-.025:return 0.
  return -min(.0002,.001*(load-goal-.075))
 return 0.
