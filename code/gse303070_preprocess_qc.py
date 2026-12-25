"""GSE303070 preprocessing QC: RDS export vs 846,469-cell metadata alignment."""
import pandas as pd, numpy as np, os

ROOT = "C:/Users/asus/WorkBuddy/2026-12-18-20-06-33/manuscript_data"
meta = pd.read_csv(f"{ROOT}/GSE303070_All_cells_metadata.csv.gz", low_memory=False)
cells = pd.read_csv(f"{ROOT}/gse303070_cell_markers.csv", low_memory=False)
pb = pd.read_csv(f"{ROOT}/gse303070_pseudobulk_rawcounts.csv")
man = pd.read_csv(f"{ROOT}/gse303070_rds_manifest.csv")
ss = pd.read_csv(f"{ROOT}/gse303070_sampleslide_manifest.csv")

print("meta", meta.shape, "cells", cells.shape, "pb", pb.shape, "man", man.shape, "ss", ss.shape)
print("meta Barcode unique:", meta.Barcode.nunique(), "cells Barcode unique:", cells.Barcode.nunique())
common = set(meta.Barcode.astype(str)) & set(cells.Barcode.astype(str))
print("Barcode intersection:", len(common), "in meta only:", meta.Barcode.nunique() - len(common),
      "in cells only:", cells.Barcode.nunique() - len(common))

# key agreement
m = meta[["Barcode", "Sample_Slide", "Sample", "Sample_type", "Slide_short", "Donor"]].merge(
    cells[["Barcode", "Sample_Slide", "Sample", "Sample_type", "Slide_short", "Donor"]],
    on="Barcode", suffixes=("_meta", "_rds"), how="inner")
for c in ["Sample_Slide", "Sample", "Sample_type", "Slide_short", "Donor"]:
    agree = (m[c + "_meta"].astype(str) == m[c + "_rds"].astype(str)).mean()
    print(f"agreement {c}: {agree:.6f}")

# T/N composition
print("\n=== Sample_type composition (all cells) ===")
print(meta.groupby("Sample_type").size())
print("\n=== NC cells ===")
print(meta[meta.Sample == "NC"].groupby(["Sample", "Sample_type", "Slide_short", "Donor"]).size())
print("\n=== Unique Sample (excl NC) ===")
s = meta.groupby(["Sample", "Sample_type", "Donor"]).size().reset_index(name="n_cells")
print(s.groupby("Sample_type").size())
print(s.sort_values(["Sample_type", "Sample"]).to_string(index=False))

print("\n=== total counts agreement ===")
chk = meta[["Barcode", "nCount_RNA", "nFeature_RNA"]].merge(
    cells[["Barcode", "total_counts", "n_genes", "nCount_RNA", "nFeature_RNA"]],
    on="Barcode", suffixes=("_meta", "_rds"))
print("nCount_RNA equal:", (chk.nCount_RNA_meta.astype(float) == chk.nCount_RNA_rds.astype(float)).mean())
print("spearman total_counts vs meta nCount_RNA:", chk[["total_counts", "nCount_RNA_meta"]].corr(method="spearman").iloc[0, 1])
print("pb total sum:", int(pb.iloc[:, 1:].values.sum()), "cells total_counts sum:", int(cells.total_counts.sum()))
