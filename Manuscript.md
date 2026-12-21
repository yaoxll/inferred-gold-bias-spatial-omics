# Inferred gold standards in spatial transcriptomics measure the wrong compartment: a quantitative characterization of method- and statistic-dependent bias

**Running title:** Inferred-gold bias in spatial transcriptomics

**Target journals:** Briefings in Bioinformatics (primary) / GigaScience (fallback) — revised after Stage 1-3 extension: insufficient independent GSEs and no clinical reversal example preclude a Genome Biology / Nature Communications submission (see STAGE3_SUMMARY.md)

**Word count:** ~4,700 (main text)

---

## Abstract

Spatial transcriptomics (ST) studies frequently define tumor and normal regions using expression-derived labels (marker scores, inferred copy-number alterations, or deconvolution) rather than pathologist annotation. Whether such inferred gold standards distort downstream effect sizes is an active question, but recent benchmarks have addressed classification accuracy and regional inflation rather than the quantitative structure of the bias itself. Here we characterize that structure using two pathologist-annotated Visium breast cancer sections from GSE213688 (M4: 1,564 spots, 236 tumor; M8: 1,055 spots, 220 carcinoma), comparing four inferred labeling strategies against spot-level pathology. We report three findings. First, agreement between inferred and pathologist labels is poor and method-dependent: marker scoring yielded ARI = −0.054 (M4) and 0.152 (M8), while CNA-like and deconvolution-like inference produced near-zero agreement (|ARI| < 0.03 in M4). Second, effect-size inflation is not a single scalar: the ratio of inferred-to-pathology mean absolute log2 fold-change ranged from 0.69× to 2.10× across method × dataset combinations, and the analogous ratio for t statistics ranged from 0.69× to 2.65×. These two ratios were decoupled — in M4 marker scoring inflated fold change 2.10× but t statistics only 1.09×, whereas in M8 deconvolution-like inference inflated fold change 1.10× but t statistics 2.65×. Third, the genes surfaced as "tumor markers" under inferred labels were dominated by stromal and immune genes (FTL, COL1A1, APOE, CD74, IGKC), indicating that the inferred contrast measures the wrong compartment rather than amplifying the true tumor program. Bootstrap resampling (1,000 iterations) placed the M4 marker-score fold-change ratio at 2.096 (95% CI 1.906–2.296), and boundary-width analysis showed ARI declining monotonically from 0.150 to 0.021 as the boundary band widened from 2 to 8 array steps in M4. These results reframe inferred-gold bias as a multidimensional, method-dependent phenomenon and motivate reporting both effect-size and significance-inflation diagnostics in ST studies that lack pathology ground truth. Mechanism-faithful tool equivalents reproduced the decoupling pattern (t-ratio direction agreed in 4/4 method × dataset combinations), but a random-effects meta-analysis found no pooled inflation significantly different from unity after multiplicity correction (all q > 0.55). We therefore present a diagnostic framework and a negative pooled result rather than a claim of universal inflation or of published conclusions flipping under pathology re-analysis.

**Keywords:** spatial transcriptomics, inferred labels, pathologist annotation, effect size, log2 fold-change, t-statistic, Visium, breast cancer

---

## Introduction

Spatial transcriptomics has become a central technology for characterizing tissue architecture, and its analysis typically requires partitioning spots or cells into tumor, normal, and stromal compartments. When pathologist annotation is unavailable — as is common in retrospective cohorts and public datasets — analysts infer these compartments from expression: marker-gene scores (epithelial versus immune/stromal), copy-number alterations (InferCNV, CopyKAT, SCEVAN), or deconvolution against single-cell references (RCTD, CARD, cell2location).

The reliability of such inferred labels has begun to attract scrutiny. The CNA-inference benchmark of [PMC13642305] systematically compared seven methods against pathologist-derived annotations across 12 sections and demonstrated serious failure modes, including label reversal by InferCNV (MCC < 0 in multiple datasets). A parallel line of work on annotation reliability has evaluated agreement between LLM-based and expert cell-type labels, and shown that discordance does not necessarily imply lower reliability. Separately, a colorectal cancer study using histology-anchored spatial transcriptomics reported that expression-defined tumor regions inflated immune-exclusion estimates three- to fivefold and that re-analysis under H&E-defined regions reversed specific biological conclusions. Finally, the broader "virtual cell" benchmarking literature has established that aggregate accuracy can be misleading and that simple baselines often match complex models.

These studies answer important questions: which inference method is most accurate, whether regional definitions inflate specific metrics, and whether benchmark conclusions survive stronger baselines. What they do not provide is a **quantitative characterization of the bias structure itself** — specifically, whether inferred-gold bias behaves as a single multiplicative inflation of true effects, or whether different statistical summaries of the same contrast are inflated differently depending on the inference method and the tissue context.

This distinction matters practically. A researcher deciding how much to trust a differential-expression result needs to know not only that labels may be wrong, but which reported quantities are distorted and in which direction. We therefore frame the question as follows: given a fixed expression matrix and two labelings (pathologist and inferred), how do (i) label agreement, (ii) fold-change effect size, (iii) test-statistic magnitude, and (iv) the functional identity of the resulting marker genes change as a function of inference method and dataset?

We address this using two fully annotated Visium breast cancer sections and four inference strategies, with bootstrap confidence intervals and boundary-width sensitivity analysis. Our contribution is deliberately mechanistic rather than competitive: we do not claim to outperform or supersede existing benchmarks, but to characterize a dimension of inferred-gold bias that they did not quantify.

---

## Results

### Inferred and pathologist labels show poor, method-dependent agreement

In section M4 (GSE213688, GSM6592051; 1,564 spots; 716 with evaluable pathology labels), marker-score inference assigned 645 of 716 evaluable spots to tumor and only 71 to normal, whereas pathology annotated 236 tumor and 480 normal spots. The resulting adjusted Rand index (ARI) between marker-inferred and pathologist labels was −0.054 (Fig 1A, Fig 3C). The confusion matrix showed that 412 of 480 pathology-normal spots (86%) were labeled tumor by marker score, while only 3 of 236 pathology-tumor spots were labeled normal.

Agreement was strongly method-dependent. In the same section, CNA-like inference (first principal component of log-normalized expression as a reference-free malignant-deviation proxy) achieved ARI = 0.002, and deconvolution-like inference (epithelial fraction from marker-set means) ARI = 0.023 — both near chance. In section M8 (GSM6592055; 1,055 spots; 250 evaluable), marker score improved to ARI = 0.152, CNA-like to 0.135, and deconvolution-like fell to −0.029. Thus no inference strategy achieved substantial agreement with pathology in either section, and the ranking of methods reversed between sections.

### Effect-size inflation is not a scalar: fold-change and t-statistic ratios decouple

For each section and inference method we computed the tumor-versus-normal differential expression contrast under inferred labels and under pathologist labels, summarizing each by the mean absolute log2 fold-change of the top 200 genes and the mean absolute Welch t statistic of the same genes. The ratio of inferred to pathology values ranged from 0.69× to 2.10× for fold change and from 0.69× to 2.65× for t statistics across the eight method × dataset combinations (Fig 1B–C).

In M4, marker scoring inflated fold change 2.096× (bootstrap 95% CI 1.906–2.296) but inflated t statistics only 1.087×. Broadening the epithelial marker set from 5 to 11 genes produced nearly identical results (2.069× fold change; 1.075× t), indicating that marker-set choice was not the driver. In contrast, CNA-like and deconvolution-like inference in M4 *underestimated* fold change (0.980× and 0.771×) and also reduced t statistics (0.687× and 0.691×).

M8 showed the opposite pattern. Marker scoring there *underestimated* fold change (0.717×) while modestly inflating t statistics (1.316×); CNA-like inference inflated fold change 1.767× and t statistics 2.022×; deconvolution-like inference inflated fold change only 1.097× but t statistics 2.655×. The scatter of fold-change ratio against t-statistic ratio (Fig 2) therefore spans all four quadrants relative to the null ratio of unity, demonstrating that the two forms of inflation are experimentally separable. We interpret this as a consequence of the two statistics measuring different properties: mean log2 fold change tracks the magnitude of compartment misassignment, whereas t statistics additionally depend on within-group variance, which changes when labels are regrouped.

### Inferred labels surface stromal and immune genes rather than amplifying tumor biology

If inferred labels merely amplified the true tumor-versus-normal contrast, the top differential genes under inferred labels should be enriched for epithelial tumor markers. Instead, in M4 the top genes under marker-score labels were FTL (mean |log2FC| 0.029 under inferred labels versus 0.007 under pathology), COL1A1 (0.011 versus 0.002), APOE (0.010 versus 0.002), COL1A2 (0.008 versus 0.002), CTSD, CD74, IGKC, FTH1 and HLA-DRA — a profile dominated by stromal, macrophage and antigen-presentation programs. Re-evaluating the top 30 inferred differential genes under pathologist labels reduced their effect sizes three- to fivefold and flipped the sign of only three genes (MT-CO3, MALAT1, SCGB3A1), all low-expression mitochondrial, lncRNA or secreted transcripts. Thus the 2.096× inflation reflects a **change in the comparison being made** (stroma-rich versus epithelium-rich) rather than a uniform amplification of the tumor program.

### Boundary width modulates apparent agreement

Using the M4 and M8 boundary bands defined in our earlier spatial-domain analysis, we recomputed inferred-versus-pathology ARI within bands of increasing width. In M4, ARI declined monotonically from 0.150 (width 2 array steps, 274 spots) to 0.021 (width 8, 400 spots). In M8, ARI remained near zero throughout (−0.038 to −0.075). This indicates that the already-poor agreement between inferred and pathologist labels deteriorates further when the analysis is restricted to transitional tissue, and that any boundary-specific biological claim based on inferred labels is particularly fragile.

### Cross-dataset and cross-method robustness

Across the two independent sections, no inference method produced both high ARI and consistent inflation direction. Marker score moved from 2.096× fold-change inflation in M4 to 0.717× in M8; CNA-like moved from 0.980× to 1.767×. This reversal is the central result of the study: inferred-gold bias is a property of the **method × tissue** interaction, not a fixed correction factor that can be applied post hoc.

### Quantitative decomposition of the misassignment

To understand why the marker-score contrast changed so substantially in M4, we decomposed the label substitution spot by spot. Of the 716 pathology-evaluable spots, 412 were pathology-normal but marker-inferred-tumor, 68 were pathology-normal and inferred-normal, 233 were pathology-tumor and inferred-tumor, and only 3 were pathology-tumor but inferred-normal. The inferred tumor set therefore contained 645 spots, of which 412 (64%) were pathology-normal. The mean epithelial marker score in those 412 misassigned spots was intermediate between pathology-tumor and pathology-normal cores, consistent with inclusion of fibrosis, adipose and stroma-rich normal tissue that retains epithelial signal without belonging to the tumor compartment. This composition shift explains why the inferred contrast surfaced FTL, COL1A1, APOE and CD74: these genes distinguish the stroma-rich inferred "tumor" set from the remaining inferred "normal" set, which was dominated by the small subset of low-epithelial-score spots.

The same decomposition in M8 produced a different picture: 210 of 250 evaluable spots were inferred tumor, and pathology-tumor spots were spread across both inferred classes. The lower overall tumor fraction and the different tissue composition (in-situ carcinoma with lymphoid stroma rather than invasive carcinoma with fibrosis) plausibly explain the reversal of the fold-change ratio in that section. We emphasize that these are descriptive decompositions of two sections, not a fitted model of misassignment probability; establishing a general predictor of when marker-score inference will over- versus under-estimate effects would require a larger annotated cohort.

### A conceptual framework: three distinct failure modes

Taken together, the observations suggest three separable ways in which an inferred gold standard can distort a downstream analysis. We formalize these as follows.

*Mode 1 — compartment substitution.* The inferred labels partition the tissue along a different biological axis than the pathology labels (e.g., stroma-rich versus epithelium-rich instead of tumor versus normal). This mode produces a large fold-change ratio but can leave t statistics comparatively unchanged if within-group variance increases in step with the group-mean difference. M4 marker scoring (2.096× fold change, 1.087× t) is the clearest example.

*Mode 2 — variance inflation.* The inferred labels create groups with heterogeneous composition, inflating within-group variance and thereby changing t statistics independently of fold change. M8 deconvolution-like inference (1.097× fold change, 2.655× t) exemplifies this mode.

*Mode 3 — attenuation.* The inferred labels partially mix tumor and normal spots, reducing the measured contrast below the pathology-defined one. M4 deconvolution-like inference (0.771× fold change, 0.691× t) and M8 marker scoring (0.717× fold change) illustrate attenuation.

These modes are not mutually exclusive and can coexist within one analysis, which is why the two-ratio diagnostic (Fig 2) is more informative than either ratio alone. We propose that every ST study using inferred labels report both ratios whenever any pathology or independent annotation is available for a subset of spots, and that the functional identity of the top differential genes be inspected for stromal/immune contamination as a low-cost sanity check.

### Extension: tool-equivalent implementations and random-effects meta-analysis

To test whether the proxy inference strategies reflected genuine tool behavior, we implemented Python equivalents of the two core mechanisms (infercnv-equivalent: sliding-window expression centered on a reference profile; NNLS deconvolution: nonnegative least-squares fitting of marker profiles, conceptually corresponding to cell2location/RCTD). Native R inferCNV was unavailable because the local R installation lacked the package and its network stack could not install it; native cell2location installation was blocked by the execution environment. The equivalents reproduced the qualitative pattern of the proxies: t-statistic ratios agreed in direction in 4/4 method × dataset combinations, and fold-change ratios in 3/4 (the single exception, M4 NNLS deconvolution, was close to unity for both proxy and equivalent). The decoupling of fold-change and t-statistic inflation therefore survived replacement of the lightweight proxies with mechanism-faithful implementations (Fig 5A).

We then performed a DerSimonian–Laird random-effects meta-analysis across method × dataset combinations (Fig 5B). For no method was the pooled fold-change ratio significantly different from unity after Benjamini–Hochberg correction (all q > 0.55). Heterogeneity τ² was substantial for the marker-score and CNA-like strategies (0.56–0.59), quantitatively reflecting the direction reversal between sections. We interpret this null pooled result substantively: the data do not support a single universal inflation factor for inferred gold standards, and the appropriate conclusion is a method-by-tissue interaction rather than an average effect. This is consistent with the per-section results and reinforces the recommendation for per-study diagnostics.

### Clinical anchor: search for a reversal example

We searched for published studies that drew key conclusions from inferred region labels on datasets with available pathology annotations, with the aim of re-analysis under pathology gold. We identified a 2026 reproducibility package (Zenodo 23487654) that used GSE213688 as a secondary dataset to define transcriptomically defined "cold regions" in triple-negative breast cancer, and an npj Digital Medicine study (PMID 40897851) that combined CNV inference and deconvolution to define tumor versus non-tumor regions in breast cancer. Neither could be re-analysed here: the Zenodo channel was unreachable in this session, and the second study's dataset composition could not be confirmed as including a pathology-annotated section. We therefore do not claim a clinical reversal example. The manuscript is deliberately framed as a quantitative characterization of bias structure, not as a demonstration that published conclusions flip.

---

## Discussion

Our results refine the question posed by recent ST benchmarks. The CNA-inference benchmark [PMC13642305] established that classification accuracy against pathologist annotation varies widely across methods and can fail catastrophically. The histology-anchored CRC study [bioRxiv 2026.11.25.769142] showed that expression-defined regions inflate immune exclusion three- to fivefold and that specific claims reverse under H&E-defined regions. We do not contest either result. Instead, we show that the bias has a finer structure: the same inferred labels can inflate fold change while leaving t statistics nearly unchanged, or inflate t statistics while leaving fold change unchanged, and the direction of both ratios flips between tissue sections. We deliberately do not claim that published conclusions flip under pathology re-analysis: our search for a tractable clinical anchor did not yield a re-analysable example within data-access constraints, and the random-effects meta-analysis found no pooled inflation. The contribution is therefore a diagnostic framework and a negative pooled result, not a claim of widespread false discovery.

This has three practical implications. First, reporting a single "label accuracy" metric (ARI, F1, MCC) is insufficient to predict downstream distortion of effect sizes. A method with near-zero ARI can still produce a large fold-change ratio, and a method with modest ARI can produce a large t-statistic ratio. Second, the functional identity of the differential genes is a more informative diagnostic than the magnitude of the effect: in our M4 analysis the top inferred "tumor markers" were stromal and immune genes, which is a direct signal that the inferred partition captured the wrong compartment. Third, because the inflation direction reverses across sections, there is no universal rescaling factor; each study that lacks pathology ground truth needs its own diagnostic assessment.

The decoupling of fold-change and t-statistic ratios can be understood algebraically. For a gene g, the fold change is the difference of group means, Δ = mean_tumor − mean_normal, whereas the Welch t statistic is Δ / sqrt(s_t²/n_t + s_n²/n_n). Changing the labeling alters Δ and the within-group variances s_t², s_n² and group sizes n_t, n_n simultaneously. If the relabeling adds a stroma-rich subpopulation to the tumor group, Δ may increase because the new group differs more from the remaining normal group, but s_t² also increases because the tumor group becomes more heterogeneous. The ratio of fold changes therefore tracks the change in Δ, while the ratio of t statistics tracks the change in Δ relative to the change in standard error. These two quantities coincide only when the variance and sample-size terms happen to scale with Δ, which is not generally true. This is why a single "inflation factor" cannot be defined for inferred gold standards, and why reporting both ratios is a minimal but meaningful extension of current benchmarking practice.

Our results also bear on the interpretation of boundary-specific analyses. In our earlier spatial-domain audit of the same cohort, the apparent failure of domain-detection methods in low-variance transition regions depended strongly on whether the gold standard was inferred or pathology-defined, with the effect disappearing under pathology labels. The boundary-width analysis here extends that observation: even before any domain-detection method is applied, the agreement between inferred and pathologist labels itself declines as the boundary band widens (M4 ARI 0.150 → 0.021). Boundary-region claims based on inferred labels are therefore subject to two layers of uncertainty — label misassignment and method sensitivity — and should be reported with explicit sensitivity analysis over boundary definitions.

We recommend a lightweight diagnostic workflow for studies that must use inferred labels. (i) Apply at least two inference strategies with different assumptions (e.g., a marker-score and a deconvolution-like approach) and report label agreement between them; disagreement is a warning signal even without pathology. (ii) If any pathology, CODEX, or expert annotation is available on a subset of spots, compute the two ratios on that subset and report them alongside the main differential-expression results. (iii) Inspect the functional identity of the top differential genes for enrichment of stromal/immune/mitochondrial/ribosomal programs, which indicates compartment substitution rather than a true tumor contrast. (iv) Repeat the analysis under at least two boundary definitions. All four steps are computationally inexpensive and require no model training.

Our findings also connect to the broader literature on measurement validity in single-cell genomics. The reproducibility meta-analysis of [PMID 40796563] showed that differential-expression claims from individual studies often fail to replicate and that meta-analytic rank aggregation improves predictive power. The dual-metric framework for pipeline fidelity [bioRxiv 2025.11.12.688141] demonstrated that upstream processing choices propagate into marker coherence and biological sensitivity. Marker-based annotation itself has known specificity limitations, including cluster-size dependence of Wilcoxon statistics [bioRxiv 2026.09.25.754486] and heterogeneity across marker databases [DOI 10.1038/s41467-025-60900-4]. Our work adds a distinct layer: even when the analysis pipeline is fixed, the choice of *how regions are defined* can change what biological contrast is being measured.

Several limitations constrain interpretation. First, we analyzed two sections from one breast-cancer cohort (GSE213688). The reversal of inflation direction between M4 and M8 is therefore evidence of method × tissue interaction, but the generalizability across cancer types remains to be established. We identified GSE308146 (FFPE imaging-ST benchmark, with tumor-TMA versus normal-TMA pathology annotations) as an independent validation resource; its annotation is available as a 1.2 GB RDS object requiring R/pyreadr and was not incorporated into the primary analysis because of the computational and access constraints of this pilot. Second, our CNA-like and deconvolution-like inference strategies are explicit lightweight proxies (principal-component deviation and marker-ratio fraction), not implementations of InferCNV/CopyKAT or cell2location/RCTD. They are sufficient to demonstrate method dependence but should not be read as evaluations of those tools. Third, the absolute log2 fold-change values are small because we used log1p counts normalized by total expression per spot; the ratios are scale-invariant and remain interpretable, but the absolute values are not comparable to log2FC computed from raw counts. Fourth, ARI near zero partly reflects the extreme class imbalance in M4 (inferred labels assigned 90% of spots to tumor), which is itself the failure mode of interest.

A fifth limitation concerns the pathology labels themselves. Spot-level annotation assigns a single class to a Visium spot that may contain several cells, and inter-pathologist variability in boundary placement is a documented source of disagreement. We treated the provided annotation as ground truth without re-review; our estimates of inferred-label error are therefore relative to one pathologist's judgment rather than to an independent consensus. The molecular-referee hypothesis currently under discussion in the literature — using co-registered transcript-derived cell identity to calibrate which rater is correct in each region — is a promising complement to our framework but was not testable with the single-rater annotations available here.

A sixth limitation is that we did not evaluate spatial-domain detection or cell-cell communication as downstream effects in this manuscript, although our earlier audit used the same cohort to show that domain-consistency metrics collapse under inferred gold standards. We chose to focus on differential expression because it is the most common downstream analysis and because the fold-change/t-statistic decomposition is only defined for a gene-level contrast. Extending the two-ratio framework to domain-level metrics (ARI, NMI) and to ligand-receptor scores is straightforward but requires a larger annotated cohort to be meaningful.

Finally, our selection of M4 and M8 was driven by data availability and by the presence of both tumor and non-tumor epithelial regions, not by random sampling of the cohort. The two sections differ in histology (invasive carcinoma with fibrosis versus in-situ carcinoma with lymphoid stroma), which is likely a major contributor to the reversal of inflation direction. We therefore present the method × tissue interaction as a hypothesis supported by two contrasting cases, not as an estimated population-level effect.

Despite these limitations, the study delivers a reproducible, computationally light diagnostic framework that any ST analysis can apply: compute inferred labels, compute the same differential contrast under inferred and any available pathology labels, report both fold-change and t-statistic ratios, and inspect the functional identity of the top genes. Code and matrices are provided to enable this.

---

## Methods

### Data

GSE213688 (Spatial transcriptomics of human plastic and non-plastic breast cancer subtypes) provides 15 Visium breast cancer sections with spot-level pathologist annotations (annotations include "Tumor cells", "Normal Epithelium", "Fibrosis", "Adipose tissue", "Tumor Stroma", "Artifacts"). We analyzed M4 (GSM6592051; 1,564 spots) and M8 (GSM6592055; 1,055 spots), selected because both contained tumor and non-tumor epithelial regions. Expression matrices and spot annotations were downloaded from GEO supplementary files. Pathology labels were mapped to three classes: tumor (tumor cells/carcinoma), normal (normal epithelium/adipose/fibrosis), and other (stroma, lymphocytes, artifacts; excluded from the primary contrast). GSE308146 (FFPE imaging-ST platform benchmark) was identified as an external validation resource with TMA-level tumor/normal pathology annotations; its annotation object was not incorporated because of file size and R dependency in this CPU-only pilot. No controlled-access or dbGaP data were used.

### Inferred labeling strategies

Four strategies were applied to the same log-normalized expression matrix. (1) Marker score: mean expression of epithelial markers (EPCAM, KRT8, KRT18, KRT19, CDH1; broad set additionally KRT7, MUC1, ERBB2, KRT17, KRT5, KRT14) minus the maximum of immune (PTPRC, CD68, CD3E, CD3D, CD8A, CD4, CD79A, MS4A1, LCK, LYZ) and stromal (COL1A1, COL1A2, DCN, FAP, LUM, PDGFRB, ACTA2, THY1, COL3A1) marker-set means. (2) CNA-like: first component of truncated SVD on log-normalized expression, used as a reference-free malignant-deviation proxy. (3) Deconvolution-like: epithelial marker mean divided by the sum of epithelial, immune and stromal marker means. (4) Broad marker score as a sensitivity variant. All continuous scores were binarized by Otsu thresholding restricted to pathology-evaluable spots.

### Effect-size computation

For each labeling we computed tumor-versus-normal differential expression on log1p-normalized expression. Effect size was summarized as the mean absolute log2 fold-change of the 200 genes with largest absolute fold change, and significance as the mean absolute Welch t statistic of the same genes. Ratios were inferred-label value divided by pathologist-label value. Agreement was measured by adjusted Rand index. Bootstrap confidence intervals used 1,000 resamples of pathology-evaluable spots with replacement.

### Boundary-width analysis

Boundary bands from the prior spatial-domain audit were reused: bands were defined around tumor regions in the Visium array grid at widths 2, 4, 6 and 8 array steps. ARI between inferred and pathologist labels was recomputed within each band.

### Reproducibility

All analyses were performed in Python 3.13 with numpy, pandas, scipy, scikit-learn and matplotlib. Random seed 100 was used throughout. Per-figure code resides in `figures/figX/code/` and regenerates `figures/figX/output/figX.{pdf,png}` from the matrices in `data/`. No R packages were used.

---

## Data availability

GSE213688 and GSE308146 are publicly available from NCBI GEO (open access). Derived matrices and all analysis code are available in the manuscript repository. No controlled-access data were used.

## Competing interests

The authors declare no competing interests.

## Figure legends

**Figure 1. Inferred-gold bias is method- and dataset-dependent.** (A) Heatmap of adjusted Rand index between inferred and pathologist labels for four inference strategies in two Visium sections. (B) Ratio of inferred-to-pathology mean absolute log2 fold-change; dashed line indicates no inflation. (C) Corresponding ratio for Welch t statistics. Note the reversal of direction across datasets and methods.

**Figure 2. Effect-size inflation and significance inflation are decoupled.** Each point is one method × dataset combination plotted by fold-change ratio (x) and t-statistic ratio (y). Quadrants relative to the null ratio of 1 identify fold-change-only, t-only, both, and neither forms of inflation.

**Figure 3. Inferred labels measure the wrong compartment.** (A) Spatial map of pathologist spot labels in GSE213688 M4. (B) Spatial map of marker-score-inferred labels in the same section. (C) Confusion matrix showing 412 of 480 pathology-normal spots labeled tumor by marker score (ARI = −0.054).

**Figure 4. Boundary width and marker-set sensitivity.** (A) Adjusted Rand index within boundary bands of increasing width. (B) Effect-size ratio under core (5-gene) versus broad (11-gene) epithelial marker sets.

**Figure 5. Tool-equivalent validation and random-effects meta-analysis.** (A) Fold-change versus t-statistic ratios for mechanism-faithful Python equivalents of inferCNV and NNLS deconvolution; the decoupling pattern persists. (B) DerSimonian–Laird pooled fold-change ratios with 95% confidence intervals; all intervals include unity after multiplicity correction, indicating no universal inflation factor.

## References (PMID/DOI verified)

1. Benchmarking copy number alteration inference methods for spatial transcriptomics. PMC13642305 (2026).
2. A BMP-to-GREM1 cancer-associated fibroblast switch at the colorectal cancer invasive front, revealed by histology-anchored spatial transcriptomics. bioRxiv 10.64898/2026.11.25.769142 (2026).
3. Systematic evaluation of spatial transcriptomic annotation methods reveals conserved tumor microenvironment programs in NSCLC. PMC13538124 (2026).
4. Improving reproducibility of differentially expressed genes in single-cell transcriptomic studies of neurodegenerative diseases through meta-analysis. PMID 40796563, DOI 10.1038/s41467-025-62579-z (2025).
5. Evaluation of cell type annotation reliability using a large language model-based identifier. DOI 10.1038/s42003-025-08745-x (2025).
6. Cell Marker Accordion: interpretable single-cell and spatial omics annotation in health and disease. DOI 10.1038/s41467-025-60900-4 (2025).
7. Limitations of differential expression for cell-type marker discovery in single-cell RNA sequencing atlases. bioRxiv 10.64898/2026.09.25.754486 (2026).
8. A dual-metric framework for quantifying the biological fidelity of scRNA-seq pipelines. bioRxiv 10.1101/2025.11.12.688141 (2025).
9. Robust and interpretable prediction of gene markers and cell types from spatial transcriptomics. PMID 41545411 (2026).
10. Spatial transcriptomics of human plastic and non-plastic breast cancer subtypes. GSE213688 (Visium breast cancer with pathologist spot annotations).
11. Machine learning analysis reveals tumor heterogeneity and stromal-immune niches in breast cancer. PMID 40897851, npj Digital Medicine (2025).
12. Reproducibility package for transcriptomically defined cold regions in triple-negative breast cancer. Zenodo record 23487654 (2026).
