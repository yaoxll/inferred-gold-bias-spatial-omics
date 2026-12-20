"""Fig3: inferred labels measure the wrong compartment. Real GSE213688_M4 data.
Input: d2_pilot/data/gold/visium/GSM6592051_M4_*. Output: output/fig3.{pdf,png}
"""
import numpy as np,pandas as pd,h5py,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.sparse import csc_matrix
from sklearn.metrics import confusion_matrix
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.facecolor':'white',
                     'figure.facecolor':'white','savefig.facecolor':'white','axes.linewidth':0.8})
RAW='../../../../d2_pilot/data/gold/visium'; P=RAW+'/GSM6592051_M4'
with h5py.File(P+'_filtered_feature_bc_matrix.h5','r') as f:
    m=f['matrix']; X=csc_matrix((m['data'][:].astype(np.float32),m['indices'][:],m['indptr'][:]),shape=tuple(int(v) for v in m['shape'][:])).T.tocsr()
    genes=np.array([g.decode() if isinstance(g,bytes) else g for g in m['features']['name'][:]])
    bc=np.array([b.decode() if isinstance(b,bytes) else b for b in m['barcodes'][:]])
pos=pd.read_csv(P+'_tissue_positions_list.csv.gz',header=None,names=['bc','in','row','col','pxr','pxc']).set_index('bc').loc[bc]
ann=pd.read_csv(P+'_pathologist_annotations.csv.gz').set_index('Barcode')['Annotations'].reindex(bc)
def cls(a):
    if pd.isna(a):return -1
    s=str(a).lower()
    if 'tumor' in s or 'tumour' in s or 'carcinoma' in s:return 2
    if 'normal epithelium' in s or 'adipose' in s or 'fibrosis' in s:return 1
    return 0
g=np.array([cls(a) for a in ann]); valid=g>=1
Xl=np.log1p(X.toarray()/np.maximum(np.asarray(X.sum(1)).ravel()[:,None],1))
gi={x:i for i,x in enumerate(genes)}
def ms(gl):
    i=[gi[x] for x in gl if x in gi];return Xl[:,i].mean(1)
epi=['EPCAM','KRT8','KRT18','KRT19','CDH1'];imm=['PTPRC','CD68','CD3E','CD3D','CD8A','CD4','CD79A','MS4A1','LCK','LYZ'];strm=['COL1A1','COL1A2','DCN','FAP','LUM','PDGFRB','ACTA2','THY1','COL3A1']
sc=ms(epi)-np.maximum(ms(imm),ms(strm))
h,e=np.histogram(sc[valid],bins=64);c=(e[:-1]+e[1:])/2;w0=np.cumsum(h);w1=h.sum()-w0;m0=np.cumsum(h*c);m1=(h*c).sum()-m0
thr=c[np.nanargmax(np.nan_to_num(w0*w1*(m0/np.maximum(w0,1)-m1/np.maximum(w1,1))**2))]
inf=np.where(sc>=thr,2,1)

fig=plt.figure(figsize=(11,3.8)); gs=fig.add_gridspec(1,3,wspace=0.38)
# A spatial scatter (pathology)
ax=fig.add_subplot(gs[0,0])
xy=pos[['pxr','pxc']].values
for lab,col,name in [(2,'#D55E00','Tumor (pathologist)'),(1,'#0072B2','Normal (pathologist)')]:
    m=valid&(g==lab)
    ax.scatter(xy[m,0],xy[m,1],s=3,color=col,label=name,alpha=0.7)
ax.set_title('A  Pathologist spot labels (GSE213688 M4)',fontsize=9,loc='left')
ax.legend(fontsize=6.5,frameon=False,markerscale=3); ax.axis('off')
# B spatial scatter (inferred)
ax=fig.add_subplot(gs[0,1])
for lab,col,name in [(2,'#D55E00','Tumor (marker score)'),(1,'#0072B2','Normal (marker score)')]:
    m=(inf==lab)
    ax.scatter(xy[m,0],xy[m,1],s=3,color=col,label=name,alpha=0.7)
ax.set_title('B  Inferred spot labels (marker score)',fontsize=9,loc='left')
ax.legend(fontsize=6.5,frameon=False,markerscale=3); ax.axis('off')
# C confusion matrix
ax=fig.add_subplot(gs[0,2])
cm=confusion_matrix(g[valid],inf[valid])
im=ax.imshow(cm,cmap='Blues',aspect='equal')
for i in range(2):
    for j in range(2):
        ax.text(j,i,str(cm[i,j]),ha='center',va='center',fontsize=11,color='white' if cm[i,j]>300 else 'black')
ax.set_xticks([0,1]);ax.set_xticklabels(['Inferred\nnormal','Inferred\ntumor'],fontsize=8)
ax.set_yticks([0,1]);ax.set_yticklabels(['Pathology\nnormal','Pathology\ntumor'],fontsize=8)
ax.set_title('C  Label confusion (ARI = -0.054)',fontsize=9,loc='left')

for ext in ['pdf','png']:
    fig.savefig(f'../output/fig3.{ext}',dpi=300,bbox_inches='tight')
print('saved fig3')
