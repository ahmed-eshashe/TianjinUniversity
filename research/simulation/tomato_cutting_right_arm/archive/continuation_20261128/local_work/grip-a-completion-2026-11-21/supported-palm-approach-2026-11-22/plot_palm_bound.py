from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parent;v=json.loads((R/'certificate_verification.json').read_text());old=json.loads((R.parent/'ring-support-stability-2026-11-22/closer_ring_repeat_54_validation.json').read_text());values=[old['palm_gap_m']*1000,float(v['high_precision_plane_gap'])*1000,v['combined_contact_offsets']*1000];labels=['Current measured surface gap','Proven minimum gap bound\nfor every permitted pose','Combined collision contact offsets'];fig,ax=plt.subplots(figsize=(9,4.4));bars=ax.barh(range(3),values,color=['#6c7b8a','#d55e00','#0072b2'],height=.55);ax.invert_yaxis();ax.set_yticks(range(3),labels);ax.set_xlim(0,42);ax.set_xlabel('Distance in the existing controller coordinate convention (mm)');ax.set_title('Palm contact is outside the current retention envelope');ax.grid(axis='x',alpha=.2);ax.set_axisbelow(True)
for b,x in zip(bars,values):ax.text(x+.5,b.get_y()+b.get_height()/2,f'{x:.2f} mm',va='center')
fig.text(.5,.015,'Unchanged limits: 10 mm fixed-grip-point displacement and 15° rotation.\nThe bound allows all motions in that envelope, even without finger-support restrictions.',ha='center',fontsize=9);fig.tight_layout(rect=[0,.10,1,1]);fig.savefig(R/'palm_reachability_bound.png',dpi=170);plt.close(fig)
