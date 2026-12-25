# Supplementary File S1 / Supplementary Table S1 — Supplementary Methods, Label Provenance, Preprocessing QC and Sample Manifest

**Manuscript:** *Inferred gold standards in spatial transcriptomics measure the wrong compartment: a quantitative characterization of method- and statistic-dependent bias*
**Scope:** GSE303070 (CosMx SMI colorectal cancer) label provenance, RDS deserialization, cell-to-metadata alignment, five implementable cell-level inference strategies, and protein-level technical-confounding quantification. All raw numbers below are derived from real GEO files; no simulated values are used.

---

## S1.1 Label provenance (verbatim quotations)

Source: GEO series matrix `GSE303070_series_matrix.txt.gz` and the associated preprint, DOI `10.64898/2025.12.09.693138v1` ("A spatial atlas of colorectal cancer reveals the influence of stromal niches on tumour differentiation").

**Sample-level T/N labels are clinical/pathological, not marker-derived:**

> "Stage III and IV primary colorectal tumours from 15 patients and normal colonic mucosal samples from 8 patients were included in the study." (Methods 4.1)

> "Core placement was guided by the histopathological annotation of tissue blocks, excluding overly necrotic areas, as defined by an expert anatomical pathologist (Dr David Nickless)." (Methods)

> "To aid in field of view (FOV) placement, the first and last slide in each series of sequential sections was stained with haematoxylin and eosin (H&E) and digitised at 40X magnification on the Aperio AT slide scanner." (Methods)

> "Whole exome sequencing performed on adjacent primary tissue or organoids generated from this tissue confirmed the tumour specimens contained key driver mutations typically found in CRC Engel & others, 2022 (Table S1)." (Results 2.1)

No PanCK threshold, expression clustering or T/N-derived field exists in `!Sample_characteristics_ch1` of the GEO series matrix; T/N appears only in GSM titles and the `Sample_type` column of the cell metadata. PanCK is used for cell segmentation / epithelial verification ("Cell segmentation was performed using IF … PanCK and CD45 (all slides)…"), not for defining T/N.

**Cell-level malignant-epithelium calls are expression-derived (inferred, not ground truth):**

> "We exploited our findings that *FXYD5* expression is high in tumour ECs and PIGR expression is high in normal ECs to define different EC populations." (Results 2.9)

> "Once again utilising single cell data from the MMR atlas we defined tumour ECs as *FXYD5+ PIGR* low and normal ECs as *FXYD5- PIGR* high." (Results 2.9)

> "ECs from matched tumour and normal samples from the MMR atlas were annotated as 'predicted tumour' if they had any detectable *FXYD5* and 'predicted normal' if normalised *PIGR* (seurat lognorm counts) were > 1. Cells that contained both markers or where neither marker was detected were dropped." (Methods 4.11)

The authors themselves call these labels "predicted tumour / predicted normal"; therefore they are an **audited inference object**, never a validation gold standard.

**Critical feasibility fact:** *FXYD5* is present in **0/352 FOVs** of the GSE303070 CosMx panel. The published cell-level rule is therefore **not implementable** in this dataset. The five strategies audited here are our own implementable surrogates; we do **not** claim to reproduce the published cell-level classification or its bias.

**Normal-group naming:** the source describes the 8 normal specimens as "normal colonic mucosal samples from 8 patients" and does not state whether they were tumour-adjacent. They are therefore referred to throughout as *normal colonic mucosa*, never as "adjacent normal" or "peri-tumour normal".

**Repeated negative control:** the `NC` sample (DonorC, slides 7/8/9) is defined in Figure 3b caption as "a repeated normal negative control (NC)". It is flagged separately and excluded from all T/N comparisons to prevent pseudo-replication.

---

## S1.2 Supplementary Table S1 — Preprocessing QC

| QC item | Value |
|---|---|
| RDS objects in `GSE303070_Processed.tar.gz` | 353 entries (352 `Processed/*.rds` + 1 root-level duplicate excluded) |
| Seurat object structure | `Assay5`, assay name `Nanostring`, counts in `@layers$counts` (dgCMatrix) |
| Union gene panel (V1 + V2) | 1,322 genes |
| Total counts conserved (pseudobulk vs cells) | 261,622,050 |
| Cell metadata | 846,469 cells × 60 columns |
| Barcode match (RDS vs metadata) | 100% (846,469 / 846,469) |
| Identical metadata fields | `Sample`, `Sample_Slide`, `Sample_type`, `Slide_short`, `Donor`, `nCount_RNA` (all 1.000 agreement) |
| Repeated normal negative control (`NC`, DonorC, slides 7/8/9) | 11,625 cells, flagged and excluded from N group |
| Samples used in T/N analysis | **23 = 15 T + 8 N** |
| Genes tested after CPM > 1 in ≥12 samples | 1,206 |
| *FXYD5* detection in CosMx panel | 0 / 352 FOVs (NOT_FEASIBLE) |

---

## S1.3 Detailed methods for GSE303070 sample-level analysis

1. **RDS deserialization.** R 4.3.2 with `SeuratObject` was used solely to read `Assay5@layers$counts` from each RDS into flat gene-sum and cell-marker tables (`code/export_gse303070_rds.R`). No statistical analysis was performed in R.
2. **Pseudobulk DE.** Raw counts were summed per `Sample` (23 samples), converted to CPM, log2(CPM+1)-transformed, and filtered to CPM > 1 in ≥12 samples (1,206 genes). Welch two-sample t-tests (T vs N) with Benjamini–Hochberg FDR correction. Effect-size summaries: top-200 mean |log2FC| and mean |t|. True-gold summary: 2.436 / 2.243; 78 genes at q < 0.05 and |log2FC| > 1 (Supplementary Table S4).
3. **Five implementable cell-level inference strategies** (each converted to a per-sample inferred malignant fraction and binarized by Otsu thresholding; then compared with sample-level T/N truth):
   - `PIGR_low_in_Epi`: among manually annotated epithelial cells (`Manual_toplevel_pred == "Epi"`), malignant-inferred if log-normalized *PIGR* below the Otsu threshold (closest feasible surrogate to the published rule).
   - `PIGR_low_all_cells`: same *PIGR* threshold applied to all cells.
   - `marker_epi_core`: epithelial-vs-(immune+stroma) marker score over EPCAM/KRT8/KRT18/KRT19/CDH1 versus PTPRC/CD68/CD3E/CD3D/CD8A/CD4/CD79A/MS4A1/LCK/LYZ and COL1A1/COL1A2/DCN/FAP/LUM/PDGFRB/ACTA2/THY1/COL3A1.
   - `marker_epi_broad`: broad epithelial set adding KRT7/MUC1/ERBB2/KRT17/KRT5/KRT14.
   - `deconv_like`: epithelial marker mean divided by the sum of epithelial, immune and stromal marker means.
4. **Full five-strategy results** (also in Supplementary Table S2):

| Strategy | ARI (sample) | AUC | Malignant-inferred in N | Malignant-inferred in T | lfc_ratio | t_ratio |
|---|---:|---:|---:|---:|---:|---:|
| `FXYD5_PIGR_paper_rule` | NOT_FEASIBLE | — | — | — | — | — |
| `PIGR_low_in_Epi` | 0.194 | 0.858 | 17.3% | 65.5% | 0.342 | 0.881 |
| `PIGR_low_all_cells` | 0.116 | 0.808 | 54.2% | 76.8% | 0.455 | 0.626 |
| `marker_epi_core` | −0.046 | 0.533 | 54.8% | 58.3% | 0.830 | 0.709 |
| `marker_epi_broad` | 0.046 | 0.067 | 96.5% | 86.9% | 0.703 | 0.639 |
| `deconv_like` | −0.034 | 0.483 | 54.1% | 55.5% | 1.247 | 0.963 |

5. **Protein-level technical confounding.** Across epithelial cells, η² of log1p(`Mean.PanCK`) was computed for `Sample_Slide`, `Sample`, `Slide_short`, `Donor`, `PanelVer` (V1 = slides 1–5, V2 = slides 6–9) and `Sample_type` (T/N), plus within-slide T/N medians and V1/V2 drift (Supplementary Table S3):

| Factor | η²(log1p Mean.PanCK) |
|---|---:|
| `Sample_Slide` | 0.7878 |
| `Sample` | 0.7754 |
| `Slide_short` | 0.7243 |
| `Donor` | 0.6182 |
| `PanelVer` | 0.4006 |
| `Sample_type` | 0.0811 |

---

## S1.4 Supplementary Table S1 (continued) — 23-sample manifest

| Sample | n_cells | Sample_type | Donor | n_slides | slides | total_counts |
|---|---:|:---:|---|---:|---|---:|
| 118N | 25280 | N | Donor118 | 1 | 8 | 4050312 |
| 118T | 38148 | T | Donor118 | 1 | 1 | 10399611 |
| 130T | 32803 | T | Donor130 | 1 | 6 | 21059597 |
| 137T | 53726 | T | Donor137 | 1 | 9 | 7505469 |
| 142N | 45437 | N | Donor142 | 2 | 4,5 | 13359226 |
| 142T | 49918 | T | Donor142 | 1 | 9 | 5461539 |
| 150T | 28236 | T | Donor150 | 1 | 1 | 4503335 |
| 170N | 22011 | N | Donor170 | 1 | 3 | 2517414 |
| 170T | 39545 | T | Donor170 | 1 | 7 | 16253175 |
| 278N | 18901 | N | Donor278 | 1 | 8 | 5659657 |
| 278T | 37862 | T | Donor278 | 1 | 8 | 20279824 |
| 280N | 17132 | N | Donor280 | 1 | 7 | 2133890 |
| 280T | 26488 | T | Donor280 | 1 | 7 | 18113363 |
| 46T | 31848 | T | Donor46 | 1 | 8 | 11037333 |
| 64N | 39952 | N | Donor64 | 1 | 3 | 2691300 |
| 64T | 59019 | T | Donor64 | 1 | 2 | 7090146 |
| 67T | 43082 | T | Donor67 | 2 | 4,5 | 26667092 |
| 73N | 40046 | N | Donor73 | 2 | 3,5 | 8500641 |
| 73T | 62703 | T | Donor73 | 3 | 2,4,5 | 32798329 |
| 74T | 27445 | T | Donor74 | 1 | 6 | 10143901 |
| 7N | 23819 | N | Donor7 | 1 | 3 | 3060887 |
| 7T | 32299 | T | Donor7 | 1 | 9 | 12564495 |
| 92T | 39144 | T | Donor92 | 1 | 6 | 12257361 |

Excluded: `NC` (DonorC, slides 7/8/9; 11,625 cells; repeated normal negative control).
