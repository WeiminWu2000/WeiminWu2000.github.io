from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
OUT=Path(__file__).resolve().parent
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none','pdf.fonttype':42})
names=['DNA','RNA','Protein','Cell','Tissue'];size=[154,1236,96797,7815,90764];weights=[382100000,199500000,1548100000,173200000,173200000]
fig,ax=plt.subplots(figsize=(10,5));fig.subplots_adjust(left=.1,right=.97,top=.82,bottom=.25)
y=np.arange(5)
for i in y:ax.plot([size[i],weights[i]],[i,i],color='#c5cbd0',lw=2,zorder=1)
ax.scatter(size,y,color='#8754a2',s=70,label='Complete NumPy source file',zorder=3)
ax.scatter(weights,y,color='#367fa3',s=70,marker='s',label='Frozen encoder + trained head weights',zorder=3)
for i in y:ax.annotate(f'{size[i]:,} B',(size[i],i),xytext=(0,10),textcoords='offset points',ha='center',fontsize=9)
ax.set(xscale='log',xlim=(50,5e9),ylim=(4.6,-.7),yticks=y,yticklabels=names,xlabel='Bytes · logarithmic scale')
ax.legend(loc='upper center',bbox_to_anchor=(.5,1.21),ncol=2,frameon=False,fontsize=9)
ax.grid(axis='x',alpha=.15);ax.set_axisbelow(True)
fig.suptitle('Five prediction programs: 196,766 source bytes in total',fontsize=16,fontweight='bold',y=.98)
fig.text(.04,.07,'Source size includes feature extraction, coefficients, decoding, and postprocessing; it excludes Python and NumPy.\nWeight size is encoder + task head at the reported precision. Neither measure is peak memory, latency, or training cost.\nProtein comparison shown here uses ProtGPT2; protein and tissue rules were trained with large-model assistance.',fontsize=9,color='#555')
for ext in ['png','svg','pdf']:fig.savefig(OUT/f'storage.{ext}',dpi=180,bbox_inches='tight',facecolor='white')
plt.close(fig)
fig,axes=plt.subplots(2,3,figsize=(12,7.4));fig.subplots_adjust(left=.07,right=.97,top=.85,bottom=.18,hspace=.80,wspace=.40)
metrics=['Circular error ↓','AUROC ↑','Residue F1 ↑','AUROC ↑','Accuracy ↑']
rule=[.00248,.97805,.85088,.98111,.96281];ref=[.01788,.96484,.79206,.96080,.96198]
refs=['NT v2 100M\n95.52M params','RNA-FM\n99.44M params','ProtGPT2\n774.03M params','DINOv2 ViT-B/14\n86.58M params','Phikon ViT-B/16\n86.19M params']
for i,ax in enumerate(axes.flat):
 if i==5:
  ax.axis('off');ax.text(0,1,'Read the comparison carefully',fontweight='bold',fontsize=12,va='top');ax.text(0,.81,'Protein: 4 of 5 tested frozen\nmodels outscore the compact rule.\n\nRNA and tissue: paired 95%\nintervals for the differences\ninclude zero.',va='top',fontsize=11,linespacing=1.5);continue
 vals=[rule[i],ref[i]];ax.scatter([0,1],vals,color=['#8754a2','#367fa3'],s=65,zorder=3)
 for j,v in enumerate(vals):ax.annotate(f'{v:.5f}',(j,v),xytext=(0,10),textcoords='offset points',ha='center',fontsize=10,fontweight='bold')
 ax.set(xticks=[0,1],xticklabels=['Compact',refs[i]],xlim=(-.6,1.6),ylabel=metrics[i]);ax.set_title(names[i],loc='left',fontweight='bold',pad=16);ax.grid(axis='y',alpha=.15);ax.set_axisbelow(True)
 low,high=min(vals),max(vals);pad=max((high-low)*.7,.003);ax.set_ylim(max(0,low-pad),high+pad*1.6)
fig.suptitle('Task performance against selected frozen-model references',fontsize=16,fontweight='bold',y=.98)
fig.text(.04,.05,'Each panel has its own metric and scale. Point estimates from the repository; no cross-task average is implied.\nComparisons use the same evaluation examples within each task. Parameter counts include frozen backbones + task-trained heads (M = million).\nTissue: both predictors average eight views. Protein: ProtGPT2 was selected for the summary after five models were evaluated.',fontsize=10,color='#555')
for ext in ['png','svg','pdf']:fig.savefig(OUT/f'performance.{ext}',dpi=180,bbox_inches='tight',facecolor='white')
