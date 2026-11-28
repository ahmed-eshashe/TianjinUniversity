"""Read-only fast contact-loss detector; does not change safety thresholds."""
from collections import deque

class Detector:
 def __init__(self):self.history=deque(maxlen=4)
 def update(self,contacts):
  loads={p:0. for p in ['thumb','index','middle','ring','pinky']}
  for c in contacts:
   if c['part'] in loads:loads[c['part']]+=float(c['force_N'])
  self.history.append(loads)
  if len(self.history)<4:return False,loads
  mean={p:sum(x[p] for x in self.history)/4 for p in loads}
  return all(mean[p]<.2 for p in ['index','middle','ring']) and mean['thumb']>.3 and mean['pinky']>.3,mean
