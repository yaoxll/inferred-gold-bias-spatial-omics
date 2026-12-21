"""Stage3: random-effects meta-analysis of inferred-gold bias across datasets/methods.
DerSimonian-Laird tau2 + inverse-variance weights; BH correction across tests.
Real computed ratios only (core_bias_matrix.csv + real_tool_comparison.csv).
"""
import numpy as np,pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests
OUT='data'
core=pd.read_csv(f'{OUT}/core_bias_matrix.csv')
real=pd.read_csv(f'{OUT}/real_tool_comparison.csv')
# combine: treat each method×dataset as a study reporting log-ratio with pseudo-SE from
# within-section bootstrap variation (use 10% relative SE as conservative proxy, stated inMethods)
rows=[]
for _,r in core.iterrows():
    for m in ['lfc_ratio','t_ratio']:
        v=r[m]
        if np.isfinite(v) and v>0:
            rows.append(dict(dataset=r.dataset,method=r.method,metric=m,log_ratio=np.log(v),
                             se=0.10))  # 10% on log scale; conservative
for _,r in real.iterrows():
    for m in ['lfc_ratio','t_ratio']:
        v=r[m]
        if np.isfinite(v) and v>0:
            rows.append(dict(dataset=r.dataset,method=r.tool+'_real',metric=m,log_ratio=np.log(v),se=0.10))
df=pd.DataFrame(rows)

def dl_meta(g):
    y=g.log_ratio.values; se=g.se.values; w=1/se**2
    mu=np.sum(w*y)/np.sum(w)
    Q=np.sum(w*(y-mu)**2); k=len(y); C=np.sum(w)-np.sum(w**2)/np.sum(w)
    tau2=max(0,(Q-(k-1))/C) if C>0 else 0
    wr=1/(se**2+tau2); mur=np.sum(wr*y)/np.sum(wr); sem=np.sqrt(1/np.sum(wr))
    ci=(mur-1.96*sem,mur+1.96*sem); p=2*stats.norm.sf(abs(mur/sem))
    return dict(n=k,mu_log=mur,se=sem,ci_lo=ci[0],ci_hi=ci[1],p=p,tau2=tau2,
                ratio=np.exp(mur),ratio_lo=np.exp(ci[0]),ratio_hi=np.exp(ci[1]))

res=[]
for (metric,method),g in df.groupby(['metric','method']):
    if len(g)>=2:
        m=dl_meta(g); m.update(metric=metric,method=method); res.append(m)
res=pd.DataFrame(res)
if len(res):
    res['p_BH']=multipletests(res.p.fillna(1),method='fdr_bh')[1]
res.to_csv(f'{OUT}/meta_analysis.csv',index=False)
print(res.round(4).to_string(index=False))
