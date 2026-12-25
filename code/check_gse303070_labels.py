"""GSE303070 T/N label source check: PanCK stratification and bimodality audit.
Reproducible from manuscript_data/GSE303070_All_cells_metadata.csv.gz.
"""
import numpy as np
import pandas as pd
from scipy import stats

P = r"C:/Users/asus/WorkBuddy/2026-12-18-20-06-33/manuscript_data/GSE303070_All_cells_metadata.csv.gz"
OUT = r"C:/Users/asus/WorkBuddy/2026-12-18-20-06-33/manuscript_data"

df = pd.read_csv(P, low_memory=False)
df["Slide_short"] = pd.to_numeric(df["Slide_short"], errors="coerce")
df["PanelVer"] = np.where(df["Slide_short"] <= 5, "V1", "V2")
df["PanelVer"] = np.where(df["Slide_short"].isna(), "NA", df["PanelVer"])
df["isEpi"] = df["Manual_toplevel_pred"].eq("Epi")
df["isQC"] = df["Quality"].eq("High")

print("=== 1. Overall T/N ===")
print(df.groupby("Sample_type").size())
print(df.groupby("Sample_type")[["Mean.PanCK", "Max.PanCK", "Mean.CD45", "Mean.DAPI", "Area", "nCount_RNA", "nFeature_RNA"]].agg(["median", "mean"]).round(1).to_string())

print("\n=== 2. T/N among Epi (Manual_toplevel_pred == Epi) ===")
epi = df[df["isEpi"]]
print(epi.groupby("Sample_type").size())
print(epi.groupby("Sample_type")[["Mean.PanCK", "Max.PanCK", "Mean.DAPI", "Area", "nCount_RNA"]].agg(["median", "mean"]).round(1).to_string())
for c in ["Mean.PanCK", "Max.PanCK"]:
    a = epi.loc[epi["Sample_type"] == "T", c].dropna()
    b = epi.loc[epi["Sample_type"] == "N", c].dropna()
    u = stats.mannwhitneyu(a, b, alternative="two-sided")
    print(f"Epi {c}: T median={a.median():.1f} N median={b.median():.1f} ratio={a.median()/b.median():.3f} U p={u.pvalue:.3g} AUC={u.statistic/(len(a)*len(b)):.3f}")

print("\n=== 3. Sample / Slide composition ===")
comp = df.groupby(["Sample_Slide", "Sample_type", "Sample", "Slide_short", "PanelVer", "Donor"], dropna=False).agg(
    n=("Barcode", "size"),
    epi_n=("isEpi", "sum"),
    hq_n=("isQC", "sum"),
    PanCK_med=("Mean.PanCK", "median"),
    PanCK_epi_med=("Mean.PanCK", lambda s: np.nan),
).reset_index()
epi_med = epi.groupby("Sample_Slide")["Mean.PanCK"].median().rename("PanCK_epi_med")
comp = comp.merge(epi_med, on="Sample_Slide", how="left")
print(comp.sort_values(["Slide_short", "Sample_type", "Sample"]).to_string(index=False))

print("\n=== 4. Sample-level (unique Sample) summary ===")
s = df.groupby(["Sample", "Sample_type", "Donor", "Cohort"], dropna=False).agg(
    n=("Barcode", "size"), epi=("isEpi", "sum"),
    MeanPanCK=("Mean.PanCK", "mean"), MedPanCK=("Mean.PanCK", "median"),
    MedDAPI=("Mean.DAPI", "median"), MedArea=("Area", "median"),
    MedCount=("nCount_RNA", "median"), slides=("Slide_short", lambda x: ",".join(sorted(set(str(i) for i in x)))),
).reset_index()
print(s.sort_values(["Sample_type", "Sample"]).to_string(index=False))

print("\n=== 5. Panel version (V1/V2) and T/N ===")
print(df.groupby(["PanelVer", "Sample_type"]).agg(
    n=("Barcode", "size"),
    PanCK_med=("Mean.PanCK", "median"),
    PanCK_mean=("Mean.PanCK", "mean"),
    DAPI_med=("Mean.DAPI", "median"),
    Area_med=("Area", "median"),
    Count_med=("nCount_RNA", "median"),
).round(1).to_string())
print("Epi by PanelVer x Sample_type:")
print(epi.groupby(["PanelVer", "Sample_type"]).agg(
    n=("Barcode", "size"), PanCK_med=("Mean.PanCK", "median"), PanCK_mean=("Mean.PanCK", "mean"),
    DAPI_med=("Mean.DAPI", "median"), Area_med=("Area", "median"),
).round(1).to_string())

print("\n=== 6. Within-SLIDE T vs N (Epi, mixed-TN slides only) ===")
rows = []
for sl, g in epi.groupby("Slide_short"):
    t = g.loc[g["Sample_type"] == "T", "Mean.PanCK"]
    n = g.loc[g["Sample_type"] == "N", "Mean.PanCK"]
    if len(t) > 50 and len(n) > 50:
        u = stats.mannwhitneyu(t, n)
        rows.append((sl, len(t), len(n), t.median(), n.median(), t.median() / n.median(),
                     u.statistic / (len(t) * len(n)), u.pvalue))
print(pd.DataFrame(rows, columns=["Slide", "nT", "nN", "T_med", "N_med", "T_over_N", "AUC_T_gt_N", "p"]).round(4).to_string(index=False))

print("\n=== 6b. Per-slide Epi PanCK summary (all slides) ===")
sl_sum = epi.groupby(["Slide_short", "PanelVer", "Sample_type"], dropna=False).agg(
    n=("Barcode", "size"), PanCK_med=("Mean.PanCK", "median"), PanCK_q75=("Mean.PanCK", lambda s: s.quantile(0.75)),
    DAPI_med=("Mean.DAPI", "median"), Area_med=("Area", "median"), Count_med=("nCount_RNA", "median"),
).reset_index()
print(sl_sum.round(1).to_string(index=False))

print("\n=== 6c. V1 vs V2 Epi PanCK (technical drift) ===")
a = epi.loc[epi.PanelVer == "V1", "Mean.PanCK"]; b = epi.loc[epi.PanelVer == "V2", "Mean.PanCK"]
u = stats.mannwhitneyu(a, b)
print(f"V1 median={a.median():.0f} V2 median={b.median():.0f} ratio={a.median()/b.median():.2f} p={u.pvalue:.3g}")

print("\n=== 6d. Paired-donor T vs N Epi PanCK (same donor, different slides) ===")
pm = epi.groupby(["Donor", "Sample_type"])["Mean.PanCK"].median().unstack()
pm = pm.dropna(subset=["T", "N"])
pm["T_over_N"] = pm["T"] / pm["N"]
print(pm.round(1).to_string())

print("\n=== 7. Bimodality of log1p(Mean.PanCK) in Epi ===")
from sklearn.mixture import GaussianMixture
rng = np.random.default_rng(0)
for label, sub in [("T", epi[epi.Sample_type == "T"]), ("N", epi[epi.Sample_type == "N"]),
                   ("T_V1", epi[(epi.Sample_type == "T") & (epi.PanelVer == "V1")]),
                   ("N_V1", epi[(epi.Sample_type == "N") & (epi.PanelVer == "V1")]),
                   ("T_V2", epi[(epi.Sample_type == "T") & (epi.PanelVer == "V2")]),
                   ("N_V2", epi[(epi.Sample_type == "N") & (epi.PanelVer == "V2")])]:
    x = np.log1p(sub["Mean.PanCK"].dropna().values).reshape(-1, 1)
    xs = x[rng.choice(len(x), min(len(x), 60000), replace=False)]
    bics, means, weights = [], [], []
    for k in (1, 2, 3):
        gm = GaussianMixture(n_components=k, random_state=0, n_init=3).fit(xs)
        bics.append(gm.bic(xs))
        means.append(sorted(gm.means_.ravel()))
        weights.append(sorted(gm.weights_.tolist()))
    # quantiles of raw PanCK
    raw = sub["Mean.PanCK"].dropna().values
    q = np.percentile(raw, [10, 25, 50, 75, 90, 95, 99])
    print(f"{label}: n={len(x)} raw_q={np.round(q,0)} BIC1={bics[0]:.0f} BIC2={bics[1]:.0f} BIC3={bics[2]:.0f} dBIC(2-1)={bics[1]-bics[0]:+.0f} means2={np.round(np.expm1(means[1]),0)} w2={np.round(weights[1],3)}")

print("\n=== 8. Technical covariate correlation with PanCK ===")
for c in ["Mean.DAPI", "Area", "Mean.MembraneStain", "Mean.CD45", "nCount_RNA"]:
    m = df[[c, "Mean.PanCK"]].dropna()
    r = stats.spearmanr(m.iloc[:100000, 0], m.iloc[:100000, 1])
    print(f"spearman(Mean.PanCK, {c}) = {r.statistic:.3f}")
for st in ["T", "N"]:
    g = df[df.Sample_type == st]
    print(st, "Mean.PanCK/Mean.DAPI median =", round((g["Mean.PanCK"] / g["Mean.DAPI"].replace(0, np.nan)).median(), 3),
          "Mean.PanCK/Area median =", round((g["Mean.PanCK"] / g["Area"]).median(), 4))

print("\n=== 9. Epithelial fraction by Sample_type ===")
print(df.groupby("Sample_type")["isEpi"].agg(["sum", "mean"]).to_string())
print("QC_fail fraction:", df.groupby("Sample_type")["Manual_toplevel_pred"].apply(lambda s: (s == "QC_fail").mean()).to_string())
