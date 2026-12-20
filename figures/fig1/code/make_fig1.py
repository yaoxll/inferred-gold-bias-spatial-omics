"""Fig1: inferred-gold bias is method- and dataset-dependent. Real data, no placeholders.
Input: manuscript/data/core_bias_matrix.csv. Output: output/fig1.{pdf,png}
"""
import pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.facecolor':'white',
                     'figure.facecolor':'white','savefig.facecolor':'white','axes.linewidth':0.8})
df=pd.read_csv('../../../data/core_bias_matrix.csv')
methods=['marker_epi_core','marker_epi_broad','cna_like','deconv_like']
datasets=[d for d in df.dataset.unique()]
cols={'M4':'#0072B2','M8':'#E69F00','M2':'#009E73'}
fig=plt.figure(figsize=(11,3.8))
gs=fig.add_gridspec(1,3,wspace=0.42)

# A: ARI matrix heatmap
ax=fig.add_subplot(gs[0,0])
piv=df.pivot_table(index='method',columns='dataset',values='ari',aggfunc='first').reindex(methods)
im=ax.imshow(piv.values,cmap='RdBu_r',vmin=-0.1,vmax=0.25,aspect='auto')
ax.set_xticks(range(piv.shape[1])); ax.set_xticklabels(piv.columns)
ax.set_yticks(range(piv.shape[0])); ax.set_yticklabels([m.replace('_',' ') for m in piv.index],fontsize=7.5)
for i in range(piv.shape[0]):
    for j in range(piv.shape[1]):
        v=piv.values[i,j]
        if np.isfinite(v): ax.text(j,i,f'{v:.2f}',ha='center',va='center',fontsize=8,
                                   color='white' if abs(v)>0.12 else 'black')
ax.set_title('A  Agreement with pathologist gold (ARI)',fontsize=9,loc='left')
fig.colorbar(im,ax=ax,fraction=0.046,label='ARI')

# B: lfc ratio
ax=fig.add_subplot(gs[0,1])
for d in datasets:
    g=df[df.dataset==d].set_index('method').reindex(methods)
    x=np.arange(len(methods))
    ax.plot(x,g.lfc_ratio.values,'o-',color=cols.get(d,'#666'),label=d,ms=6,lw=1.5)
ax.axhline(1,color='gray',ls='--',lw=0.8)
ax.set_xticks(range(len(methods))); ax.set_xticklabels([m.replace('_','\n') for m in methods],fontsize=7)
ax.set_ylabel('Fold-change ratio (inferred / pathology)')
ax.set_title('B  Effect-size inflation varies by method',fontsize=9,loc='left')
ax.legend(fontsize=7,frameon=False); ax.grid(alpha=0.2,axis='y')

# C: t ratio
ax=fig.add_subplot(gs[0,2])
for d in datasets:
    g=df[df.dataset==d].set_index('method').reindex(methods)
    x=np.arange(len(methods))
    ax.plot(x,g.t_ratio.values,'s--',color=cols.get(d,'#666'),label=d,ms=6,lw=1.5)
ax.axhline(1,color='gray',ls='--',lw=0.8)
ax.set_xticks(range(len(methods))); ax.set_xticklabels([m.replace('_','\n') for m in methods],fontsize=7)
ax.set_ylabel('t-statistic ratio (inferred / pathology)')
ax.set_title('C  Test-statistic inflation follows a different pattern',fontsize=9,loc='left')
ax.grid(alpha=0.2,axis='y')

for ext in ['pdf','png']:
    fig.savefig(f'../output/fig1.{ext}',dpi=300,bbox_inches='tight')
print('saved fig1')
