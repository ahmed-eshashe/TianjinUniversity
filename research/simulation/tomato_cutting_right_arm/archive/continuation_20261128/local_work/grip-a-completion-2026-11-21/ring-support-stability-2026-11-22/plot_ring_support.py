from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parent
runs=[(R.parent/'pickup-placement-2026-11-22/pickup_placement_51','Previous placement continuation: failed','#7a7a7a'),(R/'closer_ring_margin_52','Higher target band only: failed','#d55e00'),(R/'closer_ring_preload_53','Extra preload: 6 s test','#0072b2'),(R/'closer_ring_repeat_54','Same control: 12 s repeat','#009e73')]
fig,ax=plt.subplots(figsize=(10,4.5));found=[];max_end=24.5
for folder,label,color in runs:
 path=folder/'bridge_result.json'
 if not path.exists():continue
 d=json.loads(path.read_text());ss=d['samples'];x=[s['elapsed_s'] for s in ss];y=[s['mean_loads']['ring'] for s in ss];ax.plot(x,y,label=label,lw=1.5,color=color);max_end=max(max_end,max(x));found.append(dict(run=folder.name,passed=d['passed'],reason=d['reason']))
ax.axhline(.3,color='#a00000',ls='--',lw=1,label='Unchanged support threshold: 0.3 N');ax.axhspan(.50,.65,color='#0072b2',alpha=.06,label='Desired band for new tests: 0.50–0.65 N');ax.set(xlim=(6,max_end+.5),ylim=(0,.8),xlabel='Seconds after completed pickup',ylabel='Ring load, 50 ms average (N)',title='Ring support at the closer pickup placement');ax.grid(alpha=.2);ax.legend(loc='upper right',fontsize=8);fig.tight_layout();fig.savefig(R/'ring_support_comparison.png',dpi=160);plt.close(fig);(R/'plot_sources.json').write_text(json.dumps(found,indent=2))
