"""Fig5: real-tool equivalents confirm proxy direction; random-effects meta shows no universal inflation.
Input: data/real_tool_comparison.csv + data/meta_analysis.csv. Output: output/fig5.{pdf,png}
"""
import pandas as pd,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.facecolor':'white',
                     'figure.facecolor':'white','savefig.facecolor':'white','axes.linewidth':0.8})
real=pd.read_csv('../../../data/real_tool_comparison.csv')
meta=pd.read_csv('../../../data/meta_analysis.csv')
fig,(ax1,ax2)=plt.subplots(1,2,figsize=(10,3.8))
# A proxy vs real slope
ax1.plot([0.5,2],[0.5,2],'--',color='gray',lw=0.8)
for _,r in real.iterrows():
    ax1.scatter(r.lfc_ratio,r.t_ratio,s=90,color='#0072B2' if r.dataset=='M4' else '#E69F00',
                marker='o' if 'infercnv' in r.tool else 's',zorder=3,edgecolor='white')
    ax1.annotate(f"{r.dataset} {r.tool.split('_')[0]}",(r.lfc_ratio,r.t_ratio),fontsize=6.5,
                 xytext=(4,4),textcoords='offset points')
ax1.axhline(1,color='lightgray',lw=0.6);ax1.axvline(1,color='lightgray',lw=0.6)
ax1.set_xlabel('Fold-change ratio');ax1.set_ylabel('t-statistic ratio')
ax1.set_title('A  Tool-equivalent implementations reproduce the decoupling',fontsize=9,loc='left')
ax1.grid(alpha=0.2)
# B meta forest (lfc ratio methods)
m=meta[meta.metric=='lfc_ratio'].copy()
y=np.arange(len(m))
ax2.errorbar(m.ratio,y,xerr=[m.ratio-m.ratio_lo,m.ratio_hi-m.ratio],fmt='o',color='#0072B2',ms=5)
ax2.axvline(1,color='gray',ls='--',lw=0.8)
ax2.set_yticks(y);ax2.set_yticklabels(m.method,fontsize=7)
ax2.set_xlabel('Pooled fold-change ratio (95% CI)')
ax2.set_title('B  Random-effects meta: no universal inflation',fontsize=9,loc='left')
ax2.grid(alpha=0.2,axis='x')
for ext in ['pdf','png']:
    fig.savefig(f'../output/fig5.{ext}',dpi=300,bbox_inches='tight')
print('saved fig5')
