# Cover letter — Briefings in Bioinformatics (primary submission)

**Manuscript title:** Inferred gold standards in spatial transcriptomics measure the wrong compartment: a quantitative characterization of method- and statistic-dependent bias

**Article type:** Methodological research / problem-solving protocol (format-free submission; 4,886 words in main text, 6 main figures, 5 numbered Supplementary Files S1–S5)

Dear Editors,

We submit our manuscript for consideration at *Briefings in Bioinformatics*. Spatial transcriptomics (ST) studies commonly partition tissue into tumour and normal compartments using expression-derived labels (marker scores, inferred copy-number alterations, deconvolution) when pathologist annotation is unavailable. Existing benchmarks have asked which inference method is most accurate and whether expression-defined regions inflate specific metrics. We address a complementary, previously unquantified question: **does inferred-gold bias behave as a single multiplicative inflation factor, or are different statistical summaries of the same contrast distorted differently depending on the inference method and the labelling unit?**

Three findings define the contribution.

1. **Log2 fold-change and t-statistic inflation decouple, and the decoupling reproduces across platforms.** In three pathologist-annotated Visium breast cancer sections (GSE213688; M4, M8, M2), mean |log2FC| ratios (0.69×–2.91×) and Welch t-statistic ratios (0.69×–2.65×) separate: M4 marker scoring inflated fold change 2.096× (bootstrap 95% CI 1.906–2.296) but t only 1.087×, whereas M8 deconvolution-like inference inflated t 2.655× with fold change 1.097×. Mechanism-faithful Python equivalents of inferCNV and NNLS deconvolution reproduced the t-ratio direction in 6/6 combinations. In an independent CosMx colorectal cancer cohort with clinical/pathology sample-level labels (GSE303070; 15 primary tumours vs 8 normal colonic mucosae, repeated normal negative control excluded), five implementable cell-level inference strategies again decoupled fold-change and t ratios (0.342–1.247× and 0.626–0.963×). A DerSimonian–Laird random-effects meta-analysis found no pooled fold-change inflation after multiplicity correction (all q > 0.34), supporting a diagnostic framework rather than a universal correction factor.

2. **Bias direction is governed by the labelling unit / platform aggregation level.** We formulate an explicit, falsifiable proposition with testable predictions: at Visium spot resolution, stroma-rich normal spots misassigned to the tumour group substitute a stroma-versus-epithelium contrast (top inferred "tumour markers" FTL, COL1A1, APOE, CD74) and predominantly inflate fold changes; at CosMx single-cell resolution averaged into sample-level pseudobulk, cell-level misassignment is diluted across tens of thousands of cells and four of five strategies attenuate rather than inflate the contrast. We do not claim that published conclusions flip under pathology re-analysis, and we do not claim cell-level gold-standard validation in GSE303070 (*FXYD5* is absent from the CosMx panel, so the published cell-level rule is not implementable; GSE303070 is used strictly at the sample level).

3. **Independent protein-level quantification of technical confounding.** In GSE303070 epithelial cells, sample × slide grouping explains η² = 0.788 of log1p(PanCK) variance versus η² = 0.081 for tumour/normal status, with a 5.76× V1/V2 panel drift and within-slide T/N direction reversals — a quantitative demonstration that technical grouping can outweigh biological labels.

The practical output is a lightweight, CPU-only four-step diagnostic workflow requiring no model training: report two inference strategies and their agreement, compute both ratios on any annotated subset, inspect top differential genes for stromal/immune contamination, and repeat under at least two boundary definitions. This complements — rather than competes with — CNA-inference accuracy benchmarks and histology-anchored single-metric studies.

All datasets are open-access NCBI GEO (GSE213688 including GSM6592058/M11, GSE303070; GSE308146 identified but not used). Derived matrices, per-figure code and Supplementary Files S1–S5 are versioned in a public Git repository with an MIT licence; no controlled-access data were used. All authors consent to submission, declare no competing interests, and confirm that no generative AI tool is listed as an author. **Use of AI tools:** generative AI assisted with manuscript drafting and code development; all analyses were executed and verified by the authors, and this is disclosed in the manuscript's "Use of artificial intelligence" statement, as required by the journal's policy. Submitting authors will provide ORCID iDs.

We believe this work fits the journal's aim of giving practical, methodologically rigorous guidance to experimental practitioners using spatial omics. We look forward to the editors' decision.

Sincerely,
[Corresponding author name, affiliation, ORCID, email]
