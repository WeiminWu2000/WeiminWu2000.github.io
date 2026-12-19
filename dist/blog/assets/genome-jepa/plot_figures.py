from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
OUT=Path(__file__).resolve().parent
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.titlesize':12,'svg.fonttype':'none','pdf.fonttype':42,'savefig.facecolor':'white'})
COLORS=['#566372','#367FA3','#8754A2']
LABELS=['Original (A)','CPT (B)','CPT + JEPA (C)']
# All values are from REPORT_MAIN.md, section 7. Error bars are SD, not CI.
METRICS=[('Predicted activity',[5.248,5.089,5.337],[.369,.135,.080],5.560,(4.6,5.9)),('Predicted accessibility (%)',[78.3,75.8,79.0],[5.7,8.8,8.5],91.9,(64,98)),('3-mer correlation',[.896,.880,.844],[.042,.072,.053],.886,(.78,.98)),('JASPAR motif correlation',[.882,.866,.855],[.009,.009,.013],.910,(.825,.93))]
def save(fig,name):
 for ext in ['svg','pdf','png']:fig.savefig(OUT/f'{name}.{ext}',dpi=180,bbox_inches='tight')
 plt.close(fig)
fig,axes=plt.subplots(2,2,figsize=(10,7.1));fig.subplots_adjust(top=.87,bottom=.15,hspace=.52,wspace=.3)
fig.suptitle('Genome-JEPA for DNA enhancer design',fontsize=17,fontweight='bold',y=.98)
for letter,ax,(title,means,sds,ref,limits) in zip('abcd',axes.flat,METRICS):
 ax.axhline(ref,color='#8B8377',ls='--',lw=1.3,label='DRAKES (published reference)')
 for i,(m,sd) in enumerate(zip(means,sds)):
  ax.errorbar(i,m,yerr=sd,fmt='o',color=COLORS[i],capsize=4,markersize=7,lw=1.6,zorder=3)
  ax.annotate(f'{m:.1f}' if letter=='b' else f'{m:.3f}',(i,m),xytext=(9,0),textcoords='offset points',va='center',fontsize=9)
 ax.set(xticks=range(3),xticklabels=LABELS,xlim=(-.5,2.7),ylim=limits)
 ax.set_title(f'{letter}  {title}',loc='left',fontweight='bold');ax.grid(axis='y',alpha=.18);ax.tick_params(axis='x',labelsize=9)
axes[0,0].legend(loc='upper left',frameon=False,fontsize=8)
fig.text(.09,.045,'Primary experiment: round 5; mean ± SD across three paired seeds. Higher is better for all four metrics.\nDRAKES is a published reference with a different model and optimizer, not a matched experimental arm.\nActivity and accessibility are model predictions; sequence correlations are resemblance measures, not functional validation.',fontsize=9,color='#555')
save(fig,'dna-design-results')
fig,axes=plt.subplots(1,2,figsize=(10,4.8));fig.subplots_adjust(top=.78,bottom=.23,wspace=.35)
fig.suptitle('JEPA improves on CPT in every seed; the original model remains competitive',fontsize=13,fontweight='bold',y=.97)
a=np.array([5.066,5.005,5.672]);b=np.array([5.142,4.936,5.190]);c=np.array([5.315,5.270,5.425]);seedcolors=['#246A8B','#947A35','#62765C']
for i in range(3):
 axes[0].plot([0,1],[b[i],c[i]],'o-',color=seedcolors[i],lw=1.5,label=f'Seed {i}')
 axes[1].plot([0,1],[a[i],c[i]],'o-',color=seedcolors[i],lw=1.5)
for ax,names,title in zip(axes,[['CPT (B)','CPT + JEPA (C)'],['Original (A)','CPT + JEPA (C)']],['a  C vs B: 3 of 3 seeds improve','b  C vs A: 2 of 3 seeds improve']):
 ax.set(xticks=[0,1],xticklabels=names,xlim=(-.25,1.25),ylim=(4.85,5.8),ylabel='Predicted activity');ax.set_title(title,loc='left',fontweight='bold');ax.grid(axis='y',alpha=.18)
axes[0].legend(frameon=False,fontsize=9,loc='upper left')
fig.text(.09,.05,'Each line connects the same seed at round 5. C − B: reported mean +0.247, paired t-test p = 0.034.\nC − A: reported mean +0.089, p = 0.65. Only three seeds; no established advantage over the original checkpoint.\nValues are transcribed from REPORT_MAIN.md; reported differences can vary slightly from rounded displayed scores.',fontsize=9,color='#555')
save(fig,'dna-design-paired-seeds')
