from pathlib import Path
import json,numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parent
fig,axs=plt.subplots(1,2,figsize=(11,4.2),layout='constrained')
for name,label,color in [('cage_balanced_closure_21','Earlier closure','#777777'),('contact_directed_seating_22b','Contact-directed fingers','#2574b8'),('palm_advance_seating_23','Palm advance + finger yielding','#d17a16')]:
 f=R/name/'result.json'
 if not f.exists():continue
 x=json.loads(f.read_text());samples=x['samples'];t=np.array([s['sim_s'] for s in samples])-3.5;rot=np.degrees([s['acquisition_rotation_rad'] for s in samples]);keep=t>=0;axs[0].plot(t[keep],rot[keep],label=label,color=color)
 g=R/(name+'_geometry_diagnostics.json')
 if g.exists():
  rows=json.loads(g.read_text())['rows'];tg=np.array([s['sim_s'] for s in rows])-3.5;gap=np.array([s['palm_gap_m'] for s in rows])*1000;keep=tg>=0;axs[1].plot(tg[keep],gap[keep],'.-',label=label,color=color)
 else:
  rows=[s for s in samples if s.get('planner',{}).get('palm_gap_m') is not None];axs[1].plot([s['sim_s']-3.5 for s in rows],[1000*s['planner']['palm_gap_m'] for s in rows],label=label,color=color)
axs[0].set_ylabel('Knife rotation relative to initial grip (degrees)');axs[1].set_ylabel('Closest handle-to-palm gap (mm)')
for a in axs:a.set_xlabel('Seconds after seating motion begins');a.grid(alpha=.2);a.set_ylim(bottom=0);a.legend(fontsize=8)
fig.suptitle('Initialized-grip diagnostics — reduced rotation is not proof of a seated grip',fontsize=12)
fig.savefig(R/'rotation_seating_comparison.png',dpi=170)
