from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np
OUT=Path(__file__).resolve().parent
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none','pdf.fonttype':42})
purple='#8754a2';blue='#367fa3';ink='#262332'
def save(fig,name):
 for ext in ['svg','png','pdf']:fig.savefig(OUT/f'{name}.{ext}',dpi=180,bbox_inches='tight',facecolor='white')
 plt.close(fig)
fig,ax=plt.subplots(figsize=(11,4.6));ax.set(xlim=(0,11),ylim=(0,4.6));ax.axis('off')
ax.text(.15,4.35,'Cancer detection in 958 bytes',fontsize=21,fontweight='bold',color=ink)
ax.text(.15,3.93,'Same 8,192 fragments per person · three measured properties',fontsize=12,color='#666')
def box(x,y,w,h,title,detail,color):
 ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.12',facecolor=color,edgecolor='#d9d5e1',lw=1))
 ax.text(x+w/2,y+h*.67,title,ha='center',va='center',fontsize=12,fontweight='bold',color=ink)
 ax.text(x+w/2,y+h*.28,detail,ha='center',va='center',fontsize=10,color='#555')
box(.2,1.2,2.2,1.6,'cfDNA fragments','One person\n8,192 sequences','#eef5fa')
for y,title,detail in [(2.7,'Length','90 bins · 100–189 bp'),(1.5,'End motifs','256 bins · both ends'),(.3,'GC content','67 bins · 18–84%')]:
 box(3.2,y,3.0,.85,title,detail,'#f4eff8')
 ax.annotate('',xy=(3.05,y+.42),xytext=(2.55,2.0),arrowprops=dict(arrowstyle='->',color=blue,lw=1.5))
 ax.annotate('',xy=(7.0,2),xytext=(6.35,y+.42),arrowprops=dict(arrowstyle='->',color=purple,lw=1.5))
box(7.15,1.2,3.35,1.6,'958-byte expression','Square-root counts\n+ quantized weights → score','#f4eff8')
ax.text(.15,-.12,'Source includes feature extraction and scoring; excludes runtime and preprocessing. No clinical decision threshold.',fontsize=9,color='#666')
save(fig,'method')
fig,axes=plt.subplots(1,3,figsize=(12.8,4.7),gridspec_kw={'width_ratios':[1.15,.95,1.35]});fig.subplots_adjust(left=.07,right=.98,top=.77,bottom=.26,wspace=.6)
ax=axes[0]
vals=np.array([.98242,.96710]);lo=np.array([.95803,.92513]);hi=np.array([.99830,.99546])
for i,c in enumerate([purple,blue]):
 ax.errorbar(vals[i],1-i,xerr=[[vals[i]-lo[i]],[hi[i]-vals[i]]],fmt='o',color=c,capsize=5,ms=7)
 ax.text(vals[i],1-i+.2,f'{vals[i]:.5f}',ha='center',fontsize=10,fontweight='bold')
ax.set(yticks=[1,0],yticklabels=['life.zip\n958 B','DNABERT-2\n116.48M'],xlim=(.9,1.004),ylim=(-.5,1.6),xlabel='Test AUROC');ax.set_title('Main test · 84 patients',loc='left',fontsize=12,fontweight='bold');ax.grid(axis='x',alpha=.15)
ax=axes[1];ax.axvline(0,color='#aaa',ls='--',lw=1)
ax.errorbar(.01531,0,xerr=[[.01531+.01985],[.05956-.01531]],fmt='o',color=purple,capsize=5,ms=7)
ax.text(.01531,.25,'+0.01531',ha='center',fontweight='bold');ax.set(xlim=(-.035,.075),ylim=(-.6,.8),yticks=[],xlabel='AUROC difference');ax.set_title('Paired difference',loc='left',fontsize=12,fontweight='bold');ax.text(.5,.05,'95% interval crosses zero',transform=ax.transAxes,ha='center',fontsize=9,color='#555');ax.grid(axis='x',alpha=.15)
ax=axes[2];x=np.arange(2)
for off,vals,c,label in [(-.10,[.52941,.83732],purple,'life.zip · 958 B'),(.10,[.84706,.81705],blue,'DNABERT-2 · 116.48M')]:
 ax.scatter(x+off,vals,color=c,s=45,label=label)
 for xx,v in zip(x+off,vals):ax.annotate(f'{v:.5f}',(xx,v),xytext=(0,12 if off<0 else -18),textcoords='offset points',ha='center',fontsize=9)
ax.axhline(.5,color='#aaa',ls='--',lw=1);ax.set(xticks=x,xticklabels=['PGDX 16xxx\n10 cases / 17 controls','PGDX 17xxx\n37 cases / 52 controls'],ylim=(.45,1),xlim=(-.5,1.5),ylabel='AUROC');ax.tick_params(axis='x',labelsize=8);ax.set_title('Sequencing-range checks',loc='left',fontsize=12,fontweight='bold');ax.grid(axis='y',alpha=.15)
fig.suptitle('Competitive on the main fold; sensitive to sequencing order',fontsize=16,fontweight='bold',y=.98)
fig.legend(*ax.get_legend_handles_labels(),loc='upper center',bbox_to_anchor=(.5,.92),ncol=2,frameon=False,fontsize=10)
fig.text(.05,.06,'Main-test intervals: 10,000 paired, class-stratified patient bootstrap draws with fitted models fixed.\nRange checks refit each model excluding that range. 116.48M counts backbone parameters only; the SVM adds storage.',fontsize=10,color='#555')
save(fig,'results')
