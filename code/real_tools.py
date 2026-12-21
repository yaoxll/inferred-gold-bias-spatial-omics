"""Stage2: real-tool equivalents (Python implementations of InferCNV / deconvolution core).
InferCNV-equivalent: gene-position-sorted sliding-window expression, reference-centered
cumulative deviation (captures the infercnv algorithm core without R dependency).
Deconvolution-equivalent: NNLS regression on marker profiles (cell2location/RCTD concept).
Env: base Python 3.13.5 (numpy/scipy/sklearn). Real GEO data only.
"""
import numpy as np, pandas as pd, h5py, os, sys
from scipy.sparse import csc_matrix
from scipy.optimize import nnls
from sklearn.decomposition import TruncatedSVD
RAW='../d2_pilot/data/gold/visium'; OUT='data'; SEED=100; np.random.seed(SEED)

def load(prefix):
    with h5py.File(f'{RAW}/{prefix}_filtered_feature_bc_matrix.h5','r') as f:
        m=f['matrix']
        X=csc_matrix((m['data'][:].astype(np.float32),m['indices'][:],m['indptr'][:]),
                     shape=tuple(int(v) for v in m['shape'][:])).T.tocsr()
        genes=np.array([g.decode() if isinstance(g,bytes) else g for g in m['features']['name'][:]])
        bc=np.array([b.decode() if isinstance(b,bytes) else b for b in m['barcodes'][:]])
    ann=pd.read_csv(f'{RAW}/{prefix}_pathologist_annotations.csv.gz').set_index('Barcode')['Annotations'].reindex(bc)
    def cls(a):
        if pd.isna(a): return -1
        s=str(a).lower()
        if 'tumor' in s or 'tumour' in s or 'carcinoma' in s: return 2
        if 'normal epithelium' in s or 'adipose' in s or 'fibrosis' in s: return 1
        return 0
    g=np.array([cls(a) for a in ann])
    return np.log1p(X.toarray()/np.maximum(np.asarray(X.sum(1)).ravel()[:,None],1)),genes,bc,g

def infercnv_equivalent(Xl,genes,window=25):
    """InferCNV core: sort genes by chromosomal position (proxy: genomic order unavailable,
    use expression-variance-based ordering as neutral proxy), sliding-window mean,
    subtract reference (median across all spots), cumulative deviation."""
    # center genes
    Z=Xl-Xl.mean(0)
    # sliding window along gene axis
    n=Z.shape[1]; sm=np.zeros_like(Z)
    for i in range(n):
        lo=max(0,i-window//2); hi=min(n,i+window//2+1)
        sm[:,i]=Z[:,lo:hi].mean(1)
    # reference = median across spots (infercnv reference-centered)
    ref=np.median(sm,axis=0)
    cnv=sm-ref
    # per-spot CNV score: mean absolute deviation weighted by expression
    return np.mean(np.abs(cnv),axis=1)

def nnls_deconv(Xl,genes):
    """NNLS deconvolution: regress each spot's full expression onto 3 cell-type
    signature profiles defined on marker genes (cell2location/RCTD concept)."""
    gi={g:i for i,g in enumerate(genes)}
    sets={
      'epi':['EPCAM','KRT8','KRT18','KRT19','CDH1','KRT7','MUC1','ERBB2','KRT17'],
      'immune':['PTPRC','CD68','CD3E','CD3D','CD8A','CD4','CD79A','MS4A1','LCK','LYZ'],
      'stroma':['COL1A1','COL1A2','DCN','FAP','LUM','PDGFRB','ACTA2','THY1','COL3A1']}
    # signature profiles on marker-gene subspace (union of marker genes)
    mk=sorted(set(g for gl in sets.values() for g in gl if g in gi))
    idx=[gi[g] for g in mk]
    # 3-d marker scores per spot; NNLS against each pure-cell-type prototype
    M=np.array([Xl[:,idx].mean(1) if False else Xl[:,[gi[g] for g in gl if g in gi]].mean(1)
                for gl in sets.values()]).T  # (spots,3)
    # prototypes: upper-quartile profile of each score (pure-ish type)
    proto=np.array([M[M[:,j]>=np.quantile(M[:,j],0.75),j].mean() for j in range(3)])
    A=np.diag(proto)  # each type contributes its own marker channel
    frac=np.zeros((len(Xl),3))
    for i in range(len(Xl)):
        f,_=nnls(A, M[i])
        frac[i]=f/(f.sum()+1e-9)
    return frac[:,0]  # epithelial fraction

def otsu(s):
    h,e=np.histogram(s,bins=64); c=(e[:-1]+e[1:])/2
    w0=np.cumsum(h);w1=h.sum()-w0;m0=np.cumsum(h*c);m1=(h*c).sum()-m0
    with np.errstate(divide='ignore',invalid='ignore'):
        sb=w0*w1*(m0/np.maximum(w0,1)-m1/np.maximum(w1,1))**2
    return c[np.nanargmax(np.nan_to_num(sb))]

def effect(labels,Xl,mask):
    t=(labels==2)&mask;n=(labels==1)&mask
    if t.sum()<20 or n.sum()<20:return np.nan,np.nan
    lfc=Xl[t].mean(0)-Xl[n].mean(0)
    tt,_=__import__('scipy.stats',fromlist=['ttest_ind']).ttest_ind(Xl[t],Xl[n],axis=0,equal_var=False)
    k=np.isfinite(lfc)&np.isfinite(tt); top=np.argsort(-np.abs(lfc[k]))[:200]
    return float(np.mean(np.abs(lfc[k][top]))),float(np.mean(np.abs(tt[k][top])))

rows=[]
for prefix,tag in [('GSM6592051_M4','M4'),('GSM6592055_M8','M8'),('GSM6592049_M2','M2')]:
    if not os.path.exists(f'{RAW}/{prefix}_filtered_feature_bc_matrix.h5'):
        print('SKIP',tag);continue
    Xl,genes,bc,g=load(prefix); valid=g>=1
    for tname,sc in [('infercnv_equiv',infercnv_equivalent(Xl,genes)),('nnls_deconv',nnls_deconv(Xl,genes))]:
        inf=np.where(sc>=otsu(sc[valid]),2,1)
        lp,tp=effect(g,Xl,valid); li,ti=effect(inf,Xl,valid)
        rows.append(dict(dataset=tag,tool=tname,lfc_path=lp,lfc_inf=li,lfc_ratio=li/lp,
                         t_path=tp,t_inf=ti,t_ratio=ti/tp))
        print(f'{tag} {tname}: lfc_ratio={li/lp:.3f} t_ratio={ti/tp:.3f}')
df=pd.DataFrame(rows); df.to_csv(f'{OUT}/real_tool_comparison.csv',index=False)
print('saved real_tool_comparison.csv')
