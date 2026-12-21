"""Fig2: decoupling of fold-change and t-statistic inflation. Real data.
Input: manuscript/data/core_bias_matrix.csv. Output: output/fig2.{pdf,png}
"""
import pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.facecolor':'white',
                     'figure.facecolor':'white','savefig.facecolor':'white','axes.linewidth':0.8})
df=pd.read_csv('../../../data/core_bias_matrix.csv')
fig,ax=plt.subplots(figsize=(5.8,4.6))
colors={'marker_epi_core':'#0072B2','marker_epi_broad':'#56B4E9','cna_like':'#E69F00','deconv_like':'#CC79A7'}
markers={'M4':'o','M8':'s','M2':'^'}
# deterministic per-method offsets to avoid label collisions
OFF={'marker_epi_core':(-14,8),'marker_epi_broad':(6,-13),'cna_like':(6,7),'deconv_like':(6,-12)}
for _,r in df.iterrows():
    ax.scatter(r.lfc_ratio,r.t_ratio,color=colors[r.method],marker=markers.get(r.dataset,'o'),
               s=110,zorder=3,edgecolor='white',linewidth=0.8)
    ax.annotate(f"{r.dataset}:{r.method.replace('epi_','')}",(r.lfc_ratio,r.t_ratio),
                fontsize=6.3,xytext=OFF[r.method],textcoords='offset points')
ax.axhline(1,color='gray',ls='--',lw=0.8); ax.axvline(1,color='gray',ls='--',lw=0.8)
ax.text(0.68,2.45,'t-inflation only',fontsize=7.5,color='#666')
ax.text(2.0,0.55,'fold-change inflation only',fontsize=7.5,color='#666')
ax.set_xlabel('Fold-change ratio (inferred / pathology)')
ax.set_ylabel('t-statistic ratio (inferred / pathology)')
ax.set_title('Effect-size inflation and significance inflation are decoupled',fontsize=9.5,pad=10)
handles=[plt.Line2D([0],[0],marker='o',color='w',markerfacecolor=c,markersize=7,label=m) for m,c in colors.items()]
handles+= [plt.Line2D([0],[0],marker=mk,color='gray',markersize=7,label=d,linestyle='') for d,mk in markers.items() if d in df.dataset.values]
ax.legend(handles=handles,fontsize=7,frameon=False,ncol=2)
ax.grid(alpha=0.2)
ax.set_xlim(0.5,2.4); ax.set_ylim(0.4,2.9)
for ext in ['pdf','png']:
    fig.savefig(f'../output/fig2.{ext}',dpi=300,bbox_inches='tight')
print('saved fig2')
