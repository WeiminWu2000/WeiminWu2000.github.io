from pathlib import Path
import csv
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
OUT=Path(__file__).resolve().parent
rows=list(csv.DictReader((OUT/'wilk-scores.csv').open()))
def score(method,donor,metric):return float(next(r[metric] for r in rows if r['method']==method and int(r['donor'])==donor))
def vec(method,metric):
 return np.array([np.mean([score(method+str(s),d,metric) for s in [17,42,73]]) if method in ['B','C'] else score(method,d,metric) for d in range(1,14)])
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none','pdf.fonttype':42})
fig,axes=plt.subplots(1,2,figsize=(12,5.8));fig.subplots_adjust(left=.08,right=.95,top=.80,bottom=.25,wspace=.4)
a=axes[0];delta=vec('C','AvgBIO')-vec('B','AvgBIO');colors=['#8754A2' if x>0 else '#82918a' for x in delta]
a.bar(range(1,14),delta,color=colors,width=.65);a.axhline(0,color='#555',lw=1);a.set(xticks=range(1,14),xlabel='Wilk donor',ylabel='AvgBIO gain over matched control');a.set_title('a  JEPA improves 11 of 13 donors',loc='left',fontweight='bold',pad=18);a.grid(axis='y',alpha=.15);a.set_axisbelow(True)
a=axes[1];methods=['A','scFoundation_native','C'];labels=['scGPT','scFoundation','VC-JEPA'];v=[vec(m,'ARI').mean() for m in methods]
a.bar(range(3),v,color=['#566372','#367FA3','#8754A2'],width=.58);a.set(xticks=range(3),xticklabels=labels,ylim=(0,.65),ylabel='Adjusted Rand index (ARI)');a.set_title('b  Higher ARI than public model baselines',loc='left',fontweight='bold',pad=18)
for i,x in enumerate(v):a.text(i,x+.013,f'{x:.5f}',ha='center',fontweight='bold')
a.grid(axis='y',alpha=.15);a.set_axisbelow(True)
fig.suptitle('VC-JEPA on Wilk: 25,020 cells from 13 donors',fontsize=17,fontweight='bold',y=.96)
fig.text(.04,.08,'Three VC-JEPA seeds are averaged within each donor; donors receive equal weight.\nLeft: matched adapter comparison. Right: complete pipelines versus frozen public checkpoints.\nNative PCA and frozen scGPT + PCA achieve higher scores; this is not an all-baseline superiority claim.',fontsize=10,color='#555')
for ext in ['svg','pdf','png']:fig.savefig(OUT/f'wilk-results.{ext}',dpi=180,bbox_inches='tight',facecolor='white')
assert (delta>0).sum()==11
for m in ['B','C','A','scFoundation_native','PCA_native','untrained']:print(m, 'ARI',round(vec(m,'ARI').mean(),5),'AvgBIO',round(vec(m,'AvgBIO').mean(),5))
