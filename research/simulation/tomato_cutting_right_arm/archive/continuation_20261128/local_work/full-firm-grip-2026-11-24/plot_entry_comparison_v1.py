from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent
cases=[('checkpoint_combined_entry_03','Wrist correction'),('checkpoint_combined_entry_04','Slower advance'),('checkpoint_combined_pivot_01','Stronger wrist correction'),('checkpoint_combined_pivot_02','Coupled correction — interrupted')]
fig,axes=plt.subplots(3,1,figsize=(10,9),sharex=True,layout='constrained')
for name,label in cases:
 rows=[json.loads(x) for x in (P/name/'onboard_roll_progress.jsonl').read_text().splitlines()];t=[r['elapsed_s'] for r in rows];style='--' if 'interrupted' in label else '-'
 for ax,key,scale in zip(axes,['knife_position_error_m','palm_progress_m','board_support_N'],[1000,1000,1]):ax.plot(t,[r[key]*scale for r in rows],style,label=label,linewidth=1.7)
axes[0].axhline(1,color='black',linestyle=':',label='Original drift stop');axes[0].set_ylabel('Knife drift (mm)');axes[0].legend(fontsize=8,ncol=2)
axes[1].axhline(0,color='grey',linewidth=.8);axes[1].axhline(.860468,color='black',linestyle=':');axes[1].set_ylabel('Palm-gap reduction (mm)');axes[1].text(.02,.9,'Dotted line: required entry progress',transform=axes[1].transAxes,fontsize=9)
axes[2].axhspan(.8,1.2,color='grey',alpha=.1);axes[2].set_ylabel('Board load (N)');axes[2].set_xlabel('Seconds after force handover')
for ax in axes:ax.grid(alpha=.2)
fig.suptitle('Native entry diagnostics: no palm-supported grip achieved',fontsize=14)
fig.savefig(P/'entry_comparison_v1.png',dpi=140);plt.close(fig)
print(P/'entry_comparison_v1.png')
