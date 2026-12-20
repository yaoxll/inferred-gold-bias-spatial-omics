"""Fig4: boundary-width sensitivity and marker-set robustness. Real data.
Input: manuscript/data/{boundary_width_ari.csv,core_bias_matrix.csv}. Output: output/fig4.{pdf,png}
"""
import pandas as pd,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.facecolor':'white',
                     'figure.facecolor':'white','savefig.facecolor':'white','axes.linewidth':0.8})
bw=pd.read_csv('../../../data/boundary_width_ari.csv')
cb=pd.read_csv('../../../data/core_bias_matrix.csv')
fig,(ax1,ax2)=plt.subplots(1,2,figsize=(9.5,3.6))
# A boundary width
for d,c in [('M4','#0072B2'),('M8','#E69F00')]:
    g=bw[bw.dataset==d].sort_values('band_width')
    ax1.plot(g.band_width,g.ari,'o-',color=c,label=f'{d} (n={int(g.n.iloc[0])}-{int(g.n.iloc[-1])})',lw=1.8,ms=6)
ax1.axhline(0,color='gray',ls='--',lw=0.8)
ax1.set_xlabel('Boundary band width (array steps)');ax1.set_ylabel('ARI (inferred vs pathology)')
ax1.set_title('A  Agreement degrades with wider boundary bands',fontsize=9,loc='left')
ax1.legend(fontsize=7,frameon=False);ax1.grid(alpha=0.2)
# B marker set sensitivity (slope graph core vs broad)
piv=cb[cb.method.str.startswith('marker')].pivot_table(index='dataset',columns='method',values='lfc_ratio')
for d,row in piv.iterrows():
    ax2.plot([0,1],[row['marker_epi_core'],row['marker_epi_broad']],'o-',
             color='#0072B2' if d=='M4' else '#E69F00',lw=2,ms=7,label=d)
ax2.axhline(1,color='gray',ls='--',lw=0.8)
ax2.set_xticks([0,1]);ax2.set_xticklabels(['Core marker set\n(5 genes)','Broad marker set\n(11 genes)'],fontsize=8)
ax2.set_ylabel('Fold-change ratio (inferred / pathology)')
ax2.set_title('B  Marker-set choice barely changes the bias',fontsize=9,loc='left')
ax2.legend(fontsize=7,frameon=False);ax2.grid(alpha=0.2,axis='y')
for ext in ['pdf','png']:
    fig.savefig(f'../output/fig4.{ext}',dpi=300,bbox_inches='tight')
print('saved fig4')
