"""GSE303070 SAMPLE-LEVEL cross-platform validation (no cell-level gold-standard claims).

Modules:
  II  pseudobulk DE T vs N (pathologist/clinical sample-level true labels) + lfc/t decoupling
  III cell-level inferred labels (PIGR proxy, Visium-isomorphic markers) audited at sample level
  IV  technical batch quantification (PanCK eta2, within-slide reversal, V1/V2 drift)
"""
import os, json
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.metrics import adjusted_rand_score, roc_auc_score, confusion_matrix
from statsmodels.stats.multitest import multipletests

ROOT = "C:/Users/asus/WorkBuddy/2026-12-18-20-06-33/manuscript_data"
OUT = "C:/Users/asus/WorkBuddy/2026-12-18-20-06-33/manuscript"
SEED = 100
np.random.seed(SEED)

SETS = {
    "epi_core": ["EPCAM", "KRT8", "KRT18", "KRT19", "CDH1"],
    "epi_broad": ["EPCAM", "KRT8", "KRT18", "KRT19", "CDH1", "KRT7", "ERBB2", "KRT17", "KRT5", "KRT14"],
    "immune": ["PTPRC", "CD68", "CD3E", "CD3D", "CD8A", "CD4", "CD79A", "MS4A1", "LYZ"],
    "stroma": ["COL1A1", "COL1A2", "DCN", "FAP", "LUM", "PDGFRB", "ACTA2", "COL3A1"],
}

def otsu(s):
    s = np.asarray(s, float)
    h, e = np.histogram(s, bins=64)
    c = (e[:-1] + e[1:]) / 2
    w0 = np.cumsum(h); w1 = h.sum() - w0
    m0 = np.cumsum(h * c); m1 = (h * c).sum() - m0
    with np.errstate(divide="ignore", invalid="ignore"):
        sb = w0 * w1 * (m0 / np.maximum(w0, 1) - m1 / np.maximum(w1, 1)) ** 2
    return float(c[np.nanargmax(np.nan_to_num(sb))])

def de_contrast(X, labels):
    """Welch t-test on log2(CPM+1) matrix X (samples x genes), labels 1/2."""
    t = labels == 2; n = labels == 1
    lfc = X[t].mean(0) - X[n].mean(0)
    tt, pp = stats.ttest_ind(X[t], X[n], axis=0, equal_var=False)
    q = multipletests(np.nan_to_num(pp, nan=1.0), method="fdr_bh")[1]
    k = np.isfinite(lfc) & np.isfinite(tt)
    top = np.argsort(-np.abs(lfc * k))[:200]
    return dict(lfc=lfc, t=tt, p=pp, q=q,
                mean_abs_lfc_top200=float(np.mean(np.abs(lfc[top]))),
                mean_abs_t_top200=float(np.mean(np.abs(tt[top]))),
                mean_abs_lfc_all=float(np.mean(np.abs(lfc[k]))),
                mean_abs_t_all=float(np.mean(np.abs(tt[k]))),
                n_sig_q05=int(((q < 0.05) & (np.abs(lfc) > 1)).sum()))

# ------------------------------------------------------------------ load
meta = pd.read_csv(f"{ROOT}/GSE303070_All_cells_metadata.csv.gz", low_memory=False)
pb = pd.read_csv(f"{ROOT}/gse303070_pseudobulk_rawcounts.csv")
cells = pd.read_csv(f"{ROOT}/gse303070_cell_markers.csv", low_memory=False)
ss = pd.read_csv(f"{ROOT}/gse303070_sampleslide_manifest.csv")
man = pd.read_csv(f"{ROOT}/gse303070_rds_manifest.csv")
assert len(cells) == len(meta) == 846469

# ------------------------------------------------------------------ II. pseudobulk
pb_long = pb.melt(id_vars="Gene", var_name="Sample_Slide", value_name="count")
pb_long["Sample"] = pb_long["Sample_Slide"].str.split().str[0]
ss_map = ss[["Sample_Slide", "Sample", "Sample_type", "Slide_short", "Donor"]].drop_duplicates("Sample_Slide")
pb_long = pb_long.merge(ss_map, on=["Sample_Slide", "Sample"], how="left")
pb_long = pb_long[~pb_long.Sample.eq("NC")]  # exclude NC pseudoreplicate
sample_pb = pb_long.groupby(["Gene", "Sample", "Sample_type"], dropna=False)["count"].sum().reset_index()
mat = sample_pb.pivot(index="Sample", columns="Gene", values="count")
sinfo = (meta[meta.Sample != "NC"].groupby("Sample")
         .agg(n_cells=("Barcode", "size"), Sample_type=("Sample_type", "first"),
              Donor=("Donor", "first"), n_slides=("Slide_short", "nunique"),
              slides=("Slide_short", lambda x: ",".join(sorted(set(str(i) for i in x)))))
         .loc[mat.index].reset_index())
tot = mat.sum(1)
cpm = mat.div(tot, axis=0) * 1e6
keep = (cpm > 1).sum(0) >= 12
X = np.log2(cpm.loc[:, keep] + 1)
y_true = (sinfo.set_index("Sample").loc[X.index, "Sample_type"].eq("T")).astype(int).values + 1
print("pseudobulk X:", X.shape, "T/N:", (y_true == 2).sum(), (y_true == 1).sum())

de_true = de_contrast(X.values, y_true)
de_df = pd.DataFrame({
    "Gene": X.columns, "lfc_true": de_true["lfc"], "t_true": de_true["t"],
    "p_true": de_true["p"], "q_true": de_true["q"]}).sort_values("p_true")
sinfo["total_counts"] = tot.reindex(sinfo.Sample).values
top_genes = de_df.sort_values("lfc_true", key=abs, ascending=False).head(30)[["Gene", "lfc_true", "t_true", "q_true"]]

summary_rows = [{
    "analysis": "pseudobulk_sample_level_GSE303070", "n_samples": X.shape[0],
    "n_T": int((y_true == 2).sum()), "n_N": int((y_true == 1).sum()),
    "n_genes_tested": X.shape[1],
    "mean_abs_lfc_top200": de_true["mean_abs_lfc_top200"],
    "mean_abs_t_top200": de_true["mean_abs_t_top200"],
    "mean_abs_lfc_all": de_true["mean_abs_lfc_all"],
    "mean_abs_t_all": de_true["mean_abs_t_all"],
    "n_sig_q05_lfc1": de_true["n_sig_q05"],
}]

# ------------------------------------------------------------------ III. cell-level inferred labels (AUDIT OBJECT)
mk_genes = [c for c in cells.columns if c in set(sum(SETS.values(), [])) | {"PIGR", "CEACAM6", "TACSTD2", "AGR2", "OLFM4", "REG1A", "KRT20", "S100A8", "S100A9", "CXCL8"}]
Xc = np.log1p(cells[mk_genes].values / np.maximum(cells["total_counts"].values[:, None], 1))
gi = {g: i for i, g in enumerate(mk_genes)}
def ms(key):
    idx = [gi[g] for g in SETS[key] if g in gi]
    return Xc[:, idx].mean(1)
def score(key):
    return ms(key) - np.maximum(ms("immune"), ms("stroma"))

valid = cells["Manual_toplevel_pred"].ne("QC_fail").values
epi = cells["Manual_toplevel_pred"].eq("Epi").values
pigr = cells["PIGR"].values

inferred = {}
inferred["FXYD5_PIGR_paper_rule"] = None  # FXYD5 absent from all 352 FOVs
inferred["PIGR_low_in_Epi"] = np.where(epi, np.where(pigr == 0, 2, 1), 0)
inferred["PIGR_low_all_cells"] = np.where(pigr == 0, 2, 1)
for key in ["marker_epi_core", "marker_epi_broad"]:
    sc = score("epi_core" if key == "marker_epi_core" else "epi_broad")
    thr = otsu(sc[valid])
    inferred[key] = np.where(valid, np.where(sc >= thr, 2, 1), 0)
sc_d = ms("epi_broad") / (ms("epi_broad") + ms("immune") + ms("stroma") + 1e-9)
inferred["deconv_like"] = np.where(valid, np.where(sc_d >= otsu(sc_d[valid]), 2, 1), 0)

cell_sample = cells["Sample"].values
audit_rows = []
conf_rows = []
de_method_rows = []
for mname, lab in inferred.items():
    if lab is None:
        audit_rows.append(dict(method=mname, status="NOT_FEASIBLE", reason="FXYD5 absent in 0/352 FOVs",
                               n_scored=0, ARI_sample=np.nan, AUC_sample=np.nan,
                               frac_malignant_in_N=np.nan, frac_malignant_in_T=np.nan,
                               lfc_ratio=np.nan, t_ratio=np.nan))
        continue
    d = pd.DataFrame({"Sample": cell_sample, "lab": lab})
    d = d[d.lab > 0]
    frac = d.groupby("Sample")["lab"].apply(lambda s: (s == 2).mean())
    frac = frac.reindex(X.index)
    thr_s = otsu(frac.values) if len(np.unique(frac.values)) > 1 else np.nan
    inf_s = np.where(frac.values >= thr_s, 2, 1)
    ari = adjusted_rand_score(y_true, inf_s)
    auc = roc_auc_score(y_true, frac.values)
    cm = confusion_matrix(y_true, inf_s, labels=[1, 2])
    fN = float(frac[y_true == 1].mean()); fT = float(frac[y_true == 2].mean())
    de_i = de_contrast(X.values, inf_s)
    lfc_r = de_i["mean_abs_lfc_top200"] / de_true["mean_abs_lfc_top200"]
    t_r = de_i["mean_abs_t_top200"] / de_true["mean_abs_t_top200"]
    audit_rows.append(dict(method=mname, status="OK", reason="", n_scored=int(len(d)),
                           ARI_sample=ari, AUC_sample=auc, sample_threshold=thr_s,
                           frac_malignant_in_N=fN, frac_malignant_in_T=fT,
                           delta_T_minus_N=fT - fN,
                           lfc_true=de_true["mean_abs_lfc_top200"],
                           lfc_inf=de_i["mean_abs_lfc_top200"], lfc_ratio=lfc_r,
                           t_true=de_true["mean_abs_t_top200"],
                           t_inf=de_i["mean_abs_t_top200"], t_ratio=t_r,
                           n_sig_q05_lfc1=de_i["n_sig_q05"]))
    for r, c, nm in zip([1, 1, 2, 2], [1, 2, 1, 2], ["N->N", "N->T", "T->N", "T->T"]):
        conf_rows.append(dict(method=mname, cell=nm, true_label={1: "N", 2: "T"}[r],
                              inferred_label={1: "N", 2: "T"}[c], n_samples=int(cm[r - 1, c - 1])))
    de_method_rows.append(dict(method=mname, Gene=X.columns,
                               lfc_inf=de_i["lfc"], t_inf=de_i["t"], q_inf=de_i["q"]))
    print(f"{mname}: ARI={ari:.3f} AUC={auc:.3f} fN={fN:.3f} fT={fT:.3f} lfc_ratio={lfc_r:.3f} t_ratio={t_r:.3f}")

audit_df = pd.DataFrame(audit_rows)
conf_df = pd.DataFrame(conf_rows)
# per-sample inferred fraction table
frac_tab = pd.DataFrame({"Sample": X.index, "true_label": np.where(y_true == 2, "T", "N")})
frac_tab["n_cells"] = sinfo.set_index("Sample").loc[X.index, "n_cells"].values
for mname, lab in inferred.items():
    if lab is None: continue
    d = pd.DataFrame({"Sample": cell_sample, "lab": lab}); d = d[d.lab > 0]
    frac_tab[mname] = d.groupby("Sample")["lab"].apply(lambda s: (s == 2).mean()).reindex(X.index).values

# ------------------------------------------------------------------ IV. batch effects
meta_p = meta.copy()
meta_p["Slide_short"] = pd.to_numeric(meta_p["Slide_short"], errors="coerce")
meta_p["PanelVer"] = np.where(meta_p["Slide_short"] <= 5, "V1", "V2")
epi_m = meta_p[meta_p.Manual_toplevel_pred.eq("Epi")]
y = np.log1p(epi_m["Mean.PanCK"].dropna().values)
def eta2(groups):
    gs = [np.log1p(g.dropna().values) for _, g in groups]
    gs = [g for g in gs if len(g) > 0]
    allv = np.concatenate(gs); grand = allv.mean()
    return float(sum(len(g) * (g.mean() - grand) ** 2 for g in gs) / ((allv - grand) ** 2).sum())
eta_rows = []
for key in ["Sample_Slide", "Slide_short", "PanelVer", "Donor", "Sample"]:
    eta_rows.append(dict(factor=key, eta2_log1p_PanCK=eta2(epi_m.groupby(key, dropna=False)["Mean.PanCK"])))
eta_rows.append(dict(factor="Sample_type", eta2_log1p_PanCK=eta2(epi_m.groupby("Sample_type", dropna=False)["Mean.PanCK"])))
eta_df = pd.DataFrame(eta_rows).sort_values("eta2_log1p_PanCK", ascending=False)

within_rows = []
for sl, g in epi_m.groupby("Slide_short"):
    t = g.loc[g.Sample_type.eq("T"), "Mean.PanCK"]
    n = g.loc[g.Sample_type.eq("N"), "Mean.PanCK"]
    if len(t) > 50 and len(n) > 50:
        u = stats.mannwhitneyu(t, n)
        within_rows.append(dict(Slide=int(sl), Panel="V1" if sl <= 5 else "V2",
                                n_T=len(t), n_N=len(n), T_median=t.median(), N_median=n.median(),
                                T_over_N=t.median() / n.median(),
                                AUC_T_gt_N=u.statistic / (len(t) * len(n)), p=u.pvalue))
within_df = pd.DataFrame(within_rows)

drift_rows = []
for pv in ["V1", "V2"]:
    for st in ["T", "N"]:
        g = epi_m[(epi_m.PanelVer == pv) & (epi_m.Sample_type == st)]
        drift_rows.append(dict(PanelVer=pv, Sample_type=st, n=len(g),
                               MeanPanCK_median=g["Mean.PanCK"].median(),
                               MeanPanCK_mean=g["Mean.PanCK"].mean(),
                               MeanDAPI_median=g["Mean.DAPI"].median()))
v1v2 = epi_m.groupby("PanelVer")["Mean.PanCK"].median()
drift_df = pd.DataFrame(drift_rows)
drift_summary = dict(V1_median=float(v1v2["V1"]), V2_median=float(v1v2["V2"]),
                     V1_over_V2=float(v1v2["V1"] / v1v2["V2"]))

# ------------------------------------------------------------------ write Excel
with pd.ExcelWriter(f"{OUT}/gse303070_pseudobulk_de.xlsx", engine="openpyxl") as w:
    pd.DataFrame(summary_rows).to_excel(w, sheet_name="summary", index=False)
    sinfo.to_excel(w, sheet_name="sample_manifest", index=False)
    de_df.to_excel(w, sheet_name="DE_true_gold", index=False)
    top_genes.to_excel(w, sheet_name="top30_true_gold", index=False)
    # per-method DE columns
    de_all = de_df[["Gene", "lfc_true", "t_true", "q_true"]].copy()
    for mname in inferred:
        if inferred[mname] is None: continue
        d = pd.DataFrame({"Sample": cell_sample, "lab": inferred[mname]})
        d = d[d.lab > 0]
        frac = d.groupby("Sample")["lab"].apply(lambda s: (s == 2).mean()).reindex(X.index)
        inf_s = np.where(frac.values >= otsu(frac.values), 2, 1)
        di = de_contrast(X.values, inf_s)
        de_all[f"lfc_{mname}"] = di["lfc"]
        de_all[f"t_{mname}"] = di["t"]
    de_all.to_excel(w, sheet_name="DE_all_methods", index=False)

with pd.ExcelWriter(f"{OUT}/gse303070_celllevel_audit.xlsx", engine="openpyxl") as w:
    audit_df.to_excel(w, sheet_name="sample_level_audit", index=False)
    conf_df.to_excel(w, sheet_name="confusion_matrix", index=False)
    frac_tab.to_excel(w, sheet_name="per_sample_inferred_fraction", index=False)
    man.to_excel(w, sheet_name="FXYD5_panel_check", index=False)

with pd.ExcelWriter(f"{OUT}/gse303070_batch_effect.xlsx", engine="openpyxl") as w:
    eta_df.to_excel(w, sheet_name="eta2_variance", index=False)
    within_df.to_excel(w, sheet_name="within_slide_TN", index=False)
    drift_df.to_excel(w, sheet_name="V1_V2_drift", index=False)
    pd.DataFrame([drift_summary]).to_excel(w, sheet_name="drift_summary", index=False)

# stats JSON for report
res = dict(
    pseudobulk=summary_rows[0],
    top30=top_genes.head(15).to_dict("records"),
    audit=audit_df.to_dict("records"),
    eta2=eta_df.to_dict("records"),
    within_slide=within_df.to_dict("records"),
    drift_summary=drift_summary,
)
with open(f"{ROOT}/gse303070_sample_level_stats.json", "w", encoding="utf-8") as f:
    json.dump(res, f, indent=2, ensure_ascii=False, default=float)
print("\n=== SUMMARY ===")
print(json.dumps(res["pseudobulk"], indent=2))
print(audit_df.to_string(index=False))
print(eta_df.to_string(index=False))
