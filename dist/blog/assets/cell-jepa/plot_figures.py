from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
OUT=Path(__file__).resolve().parent
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none','pdf.fonttype':42})
fig,axes=plt.subplots(1,2,figsize=(12,5.7),gridspec_kw={'width_ratios':[1,1.1]})
fig.subplots_adjust(left=.09,right=.97,top=.80,bottom=.24,wspace=.56)
ax=axes[0]; y=np.arange(3)
d1=[.004410,-.003317,-.003226];d2=[.031804,.018501,.048294];means=[.018107,.007592,.022534]
for i in y: ax.plot([d1[i],d2[i]],[i,i],color='#bdc4cd',lw=1.5,zorder=1)
ax.scatter(d1,y,color='#367FA3',label='Donor 1',s=50,zorder=3)
ax.scatter(d2,y,color='#b98045',marker='s',label='Donor 2',s=50,zorder=3)
ax.scatter(means,y,color='#8754A2',marker='D',label='Equal donor mean',s=60,zorder=4)
ax.axvline(0,color='#555',ls='--',lw=1);ax.set(yticks=y,yticklabels=['Seed 17','Seed 42','Seed 73'],xlim=(-.008,.055),ylim=(2.5,-.7),xlabel='AvgBIO change: CPT + JEPA − CPT')
ax.set_title('a  Paired gains by donor',loc='left',fontweight='bold',pad=20)
ax.legend(loc='upper left',bbox_to_anchor=(-.02,1.04),frameon=False,ncol=3,fontsize=9)
ax.grid(axis='x',alpha=.15);ax.set_axisbelow(True)
ax=axes[1]
labels=['Original scGPT','CPT','CPT + JEPA','scFoundation (native)','PCA (native)','scFoundation (sampled)']
vals=[.605519,.600205,.616283,.61816,.61834,.57370]; colors=['#566372','#367FA3','#8754A2','#82918a','#82918a','#82918a']
for i,(v,c) in enumerate(zip(vals,colors)):
 ax.scatter(v,i,color=c,s=65);ax.text(v+.001,i,['0.60552','0.60021','0.61628','0.61816','0.61834','0.57370'][i],va='center',fontsize=9)
ax.set(yticks=range(6),yticklabels=labels,xlim=(.565,.632),ylim=(5.6,-.7),xlabel='AvgBIO · equal weight per donor')
ax.axhline(2.5,color='#bbb',ls=':',lw=1);ax.set_title('b  Adapted model and references',loc='left',fontweight='bold',pad=20)
ax.grid(axis='x',alpha=.15);ax.set_axisbelow(True)
fig.suptitle('Cell-JEPA: Average gains, different donor responses',fontsize=16,fontweight='bold',y=.96)
fig.text(.03,.055,'Three training seeds; the same two held-out donors. CPT and JEPA scores average all three seeds.\nExternal references were added after the paired experiment and use different input processing and training histories.',fontsize=10,color='#555')
for ext in ['svg','pdf','png']:fig.savefig(OUT/f'cell-jepa-results.{ext}',dpi=180,bbox_inches='tight',facecolor='white')
