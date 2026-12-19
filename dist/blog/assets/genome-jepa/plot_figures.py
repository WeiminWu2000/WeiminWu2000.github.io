from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
out=Path(__file__).resolve().parent
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.labelsize':10,'axes.titlesize':11,'svg.fonttype':'none','pdf.fonttype':42,'savefig.facecolor':'white'})
colors=['#555F6D','#377DA3','#8755A3','#AD7636'];labels=['Original (A)','NTP (B)','NTP + JEPA (C)','NTP, matched\ncompute (Bcm)']
def finish(fig,name):
 for ext in ['svg','pdf','png']:fig.savefig(out/f'{name}.{ext}',dpi=180,bbox_inches='tight')
 plt.close(fig)
fig,axs=plt.subplots(2,2,figsize=(10,7.2));fig.subplots_adjust(hspace=.65,wspace=.38,top=.87,bottom=.13)
fig.suptitle('Genome-JEPA: small probe gains, substantial trade-offs',fontsize=16,fontweight='bold',y=.98)
ax=axs[0,0];v=[.5610,.5622,.5642,.5651]
for i,y in enumerate(v):
 ax.scatter(i,y,s=65,facecolors='white' if i==3 else colors[i],edgecolors=colors[i],linewidths=1.8,zorder=3);ax.annotate(f'{y:.4f}',(i,y),xytext=(0,9),textcoords='offset points',ha='center',fontsize=9)
ax.set(xticks=range(4),xticklabels=['A','B','C','Bcm*'],ylabel='GUE linear-probe MCC',ylim=(.559,.568),xlim=(-.5,3.5));ax.set_title('a  Frozen representations',loc='left',fontweight='bold');ax.grid(axis='y',alpha=.18)
ax=axs[0,1];v=[.0029,.0030,.0002];ax.axhline(.01,color='#9B413D',ls='--',lw=1.3,label='Required gain: +0.01 on every seed');ax.scatter(range(3),v,c=colors[2],s=60,zorder=3)
for i,y in enumerate(v):ax.annotate(f'+{y:.4f}',(i,y),xytext=(0,9),textcoords='offset points',ha='center',fontsize=9)
ax.set(xticks=range(3),xticklabels=['Seed 0','Seed 1','Seed 2'],ylim=(-.001,.013),xlim=(-.5,2.5),ylabel='MCC difference: C − B');ax.set_title('b  All seeds miss the target',loc='left',fontweight='bold');ax.legend(loc='upper center',fontsize=8,frameon=False);ax.grid(axis='y',alpha=.18)
ax=axs[1,0];v=[.6439,.6216,.5981]
for i,y in enumerate(v):ax.scatter(i,y,c=colors[i],s=65,zorder=3);ax.annotate(f'{y:.4f}',(i,y),xytext=(0,9),textcoords='offset points',ha='center',fontsize=9)
ax.set(xticks=range(3),xticklabels=['A','B','C'],ylim=(.58,.67),xlim=(-.5,2.5),ylabel='GUE full fine-tuning MCC');ax.set_title('c  Full fine-tuning reverses the ranking',loc='left',fontweight='bold');ax.grid(axis='y',alpha=.18)
ax=axs[1,1];v=[381,944,946];ax.bar(range(3),v,color=colors[1:],width=.55)
for i,y in enumerate(v):ax.text(i,y+25,str(y),ha='center',fontsize=9)
ax.set(xticks=range(3),xticklabels=['B: 500M tokens','C: 500M tokens','Bcm: 1.237B'],ylim=(0,1120),ylabel='Continued pre-training compute (PFLOPs)');ax.tick_params(axis='x',labelsize=8);ax.set_title('d  JEPA costs 2.47× at equal tokens',loc='left',fontweight='bold')
fig.text(.06,.025,'A: original GenomeOcean-100M; B: next-token continued pre-training; C: next-token + JEPA.\nScores are reported means; no uncertainty bars are supplied here. *Bcm uses one seed; A/B/C evaluation uses three paired seeds.',fontsize=9,color='#555')
finish(fig,'representation-and-compute')
fig,axs=plt.subplots(1,2,figsize=(10,4.8));fig.subplots_adjust(wspace=.55,top=.77,bottom=.24)
fig.suptitle('Design gains depend on which baseline you compare against',fontsize=15,fontweight='bold',y=.98)
ax=axs[0];v=[5.248,5.089,5.337];sd=[.369,.135,.080]
for i,(m,e) in enumerate(zip(v,sd)):
 ax.errorbar(i,m,yerr=e,fmt='o',color=colors[i],capsize=5,markersize=7,lw=1.5);ax.annotate(f'{m:.3f}',(i,m-e),xytext=(0,-17),textcoords='offset points',ha='center',fontsize=9)
ax.set(xticks=range(3),xticklabels=['Original (A)','NTP (B)','NTP + JEPA (C)'],ylabel='Predicted enhancer activity',ylim=(4.65,5.85),xlim=(-.5,2.5));ax.tick_params(axis='x',labelsize=9);ax.set_title('a  One configuration: f1, round 5',loc='left',fontweight='bold');ax.grid(axis='y',alpha=.18)
ax=axs[1];vals=[-.246,.233,-.013];names=['B − A\nEffect of NTP continuation','C − B\nAdding JEPA','C − A\nNet change from original']
ax.axvline(0,color='#888',lw=1);ax.hlines(range(3),0,vals,color=[colors[1],colors[2],colors[0]],lw=2)
for i,v in enumerate(vals):ax.scatter(v,i,color=[colors[1],colors[2],colors[0]][i],s=60);ax.annotate(f'{v:+.3f}',(v,i),xytext=(7 if v>=0 else -7,0),textcoords='offset points',va='center',ha='left' if v>=0 else 'right',fontsize=10)
ax.set(yticks=range(3),yticklabels=names,xlim=(-.39,.39),ylim=(2.5,-.5),xlabel='Mean paired difference in predicted activity');ax.tick_params(axis='y',labelsize=9);ax.set_title('b  Across all five configurations',loc='left',fontweight='bold');ax.grid(axis='x',alpha=.18)
fig.text(.06,.055,'Left: mean ± SD across three paired seeds; computational predictions, not wet-lab measurements.\nRight: descriptive means across 15 configuration–seed pairs; pairs share seeds and adaptation steps and are not fully independent.\nNo confidence intervals are shown for pooled differences. Source: supplied experiment notes, December 17–19, 2026.',fontsize=9,color='#555')
finish(fig,'design-baselines')
