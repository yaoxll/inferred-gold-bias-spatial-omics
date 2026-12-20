"""Manuscript core analysis: inferred-gold bias across pathologist-annotated Visium samples.
Real GEO data only. CPU-only. Outputs matrices used by Figures 1-4.
Datasets: GSE213688 M4 (GSM6592051), M8 (GSM6592055), M2 (GSM6592049, if available).
"""
import numpy as np, pandas as pd, h5py, os, sys
from scipy.sparse import csc_matrix
from scipy import stats
from sklearn.metrics import adjusted_rand_score
ROOT='..'; RAW=ROOT+'/d2_pilot/data/gold/visium'
SEED=100; np.random.seed(SEED)
SAMPLES=[('GSM6592051_M4','M4'),('GSM6592055_M8','M8'),('GSM6592049_M2','M2')]
OUT='data'; os.makedirs(OUT,exist_ok=True)

# marker sets (biologically motivated)
SETS={
 'epi_core':['EPCAM','KRT8','KRT18','KRT19','CDH1'],
 'epi_broad':['EPCAM','KRT8','KRT18','KRT19','CDH1','KRT7','MUC1','ERBB2','KRT17','KRT5','KRT14'],
 'immune':['PTPRC','CD68','CD3E','CD3D','CD8A','CD4','CD79A','MS4A1','LCK','LYZ'],
 'stroma':['COL1A1','COL1A2','DCN','FAP','LUM','PDGFRB','ACTA2','THY1','COL3A1'],
}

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
    Xl=np.log1p(X.toarray()/np.maximum(np.asarray(X.sum(1)).ravel()[:,None],1))
    return Xl, genes, bc, g

def otsu(s):
    h,e=np.histogram(s,bins=64); c=(e[:-1]+e[1:])/2
    w0=np.cumsum(h); w1=h.sum()-w0; m0=np.cumsum(h*c); m1=(h*c).sum()-m0
    with np.errstate(divide='ignore',invalid='ignore'):
        sb=w0*w1*(m0/np.maximum(w0,1)-m1/np.maximum(w1,1))**2
    return c[np.nanargmax(np.nan_to_num(sb))]

def marker_score(Xl,genes,epi_key):
    gi={g:i for i,g in enumerate(genes)}
    def ms(gl):
        i=[gi[g] for g in gl if g in gi]
        return Xl[:,i].mean(1) if i else np.zeros(len(Xl))
    return ms(SETS[epi_key])-np.maximum(ms(SETS['immune']),ms(SETS['stroma']))

def cna_like(Xl,genes):
    # CNV-like: PC1 of expression as proxy for malignant deviation (no reference)
    from sklearn.decomposition import TruncatedSVD
    svd=TruncatedSVD(n_components=1,random_state=SEED)
    return svd.fit_transform(Xl).ravel()

def deconvolution_like(Xl,genes):
    # simple NNLS-like epithelial fraction from marker sets (proxy for deconvolution)
    gi={g:i for i,g in enumerate(genes)}
    e=Xl[:,[gi[g] for g in SETS['epi_broad'] if g in gi]].mean(1)
    i=Xl[:,[gi[g] for g in SETS['immune'] if g in gi]].mean(1)
    s=Xl[:,[gi[g] for g in SETS['stroma'] if g in gi]].mean(1)
    return e/(e+i+s+1e-9)

def effect(labels,Xl,mask):
    t=(labels==2)&mask; n=(labels==1)&mask
    if t.sum()<20 or n.sum()<20: return np.nan,np.nan,0,0
    lfc=Xl[t].mean(0)-Xl[n].mean(0)
    tt,pp=stats.ttest_ind(Xl[t],Xl[n],axis=0,equal_var=False)
    k=np.isfinite(lfc)&np.isfinite(tt)
    top=np.argsort(-np.abs(lfc[k]))[:200]
    return float(np.mean(np.abs(lfc[k][top]))),float(np.mean(np.abs(tt[k][top]))),int(t.sum()),int(n.sum())

rows=[]; arylist=[]
for prefix,tag in SAMPLES:
    if not os.path.exists(f'{RAW}/{prefix}_filtered_feature_bc_matrix.h5'):
        print('SKIP',tag,'no data'); continue
    Xl,genes,bc,g=load(prefix)
    valid=g>=1
    print(f'\n=== {tag}: {Xl.shape}, valid={valid.sum()} ===')
    methods={
      'marker_epi_core':marker_score(Xl,genes,'epi_core'),
      'marker_epi_broad':marker_score(Xl,genes,'epi_broad'),
      'cna_like':cna_like(Xl,genes),
      'deconv_like':deconvolution_like(Xl,genes),
    }
    for mname,sc in methods.items():
        thr=otsu(sc[valid])
        inf=np.where(sc>=thr,2,1)
        ari=adjusted_rand_score(g[valid],inf[valid])
        lf_p,t_p,_,_=effect(g,Xl,valid)
        lf_i,t_i,nt,ni=effect(inf,Xl,valid)
        rows.append(dict(dataset=tag,method=mname,ari=round(ari,4),
                         lfc_path=lf_p,lfc_inf=lf_i,lfc_ratio=lf_i/lf_p if lf_p>0 else np.nan,
                         t_path=t_p,t_inf=t_i,t_ratio=t_i/t_p if t_p>0 else np.nan,
                         n_tumor_inf=nt,n_normal_inf=ni,n_valid=int(valid.sum())))
        print(f'  {mname}: ARI={ari:.3f} lfc_ratio={lf_i/lf_p:.2f} t_ratio={t_i/t_p:.2f}')

df=pd.DataFrame(rows)
df.to_csv(OUT+'/core_bias_matrix.csv',index=False)
print('\nSaved core_bias_matrix.csv')
print(df.to_string(index=False))

# boundary width vs ARI (reuse D2 bands for M4/M8) under marker_epi_core
brows=[]
for prefix,tag in SAMPLES[:2]:
    Xl,genes,bc,g=load(prefix)
    valid=g>=1
    inf=np.where(marker_score(Xl,genes,'epi_core')>=otsu(marker_score(Xl,genes,'epi_core')[valid]),2,1)
    for X in [2,4,6,8]:
        bf=f'{ROOT}/d2_pilot/data/matrices/GSE213688_{tag}_band_A{X}.npy'
        if os.path.exists(bf):
            band=np.load(bf)
            m=valid&band
            if m.sum()>20 and len(np.unique(g[m]))>1:
                brows.append(dict(dataset=tag,band_width=X,ari=adjusted_rand_score(g[m],inf[m]),n=int(m.sum())))
bd=pd.DataFrame(brows); bd.to_csv(OUT+'/boundary_width_ari.csv',index=False)
print('\nBoundary width ARI:'); print(bd.to_string(index=False))
