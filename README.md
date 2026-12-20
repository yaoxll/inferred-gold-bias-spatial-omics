# Manuscript: Inferred-gold bias in spatial transcriptomics

方法学短文（目标 Genome Biology / Briefings in Bioinformatics / GigaScience）。
**所有结果来自真实 GEO 数据计算，无占位、无编造。**

## 目录
- `Manuscript.md` — 英文稿件（~4,040 词）
- `FIGURE_PLAN.md` — 中文图集规划（Phase 1）
- `SUBMISSION_STRATEGY.md` — 中文投稿策略
- `data/` — 分析产生的矩阵（core_bias_matrix.csv, boundary_width_ari.csv）
- `code/core_analysis.py` — 主分析（跨方法×数据集效应量）
- `figures/fig1-4/{code,output}/` — 每张图独立可复现，PDF+PNG 双格式（≥300dpi）
- `raw_data/` — 见 `../d2_pilot/data/gold/visium/`（GSE213688 M4/M8 原始 h5 + 病理注释）

## 复现
```bash
cd manuscript
python code/core_analysis.py                    # 生成 data/*.csv
cd figures/fig1/code && python make_fig1.py     # 生成 fig1.pdf/png
cd ../../fig2/code && python make_fig2.py
cd ../../fig3/code && python make_fig3.py
cd ../../fig4/code && python make_fig4.py
```
依赖：Python 3.13, numpy, pandas, scipy, scikit-learn, matplotlib。seed=100。CPU-only。

## 数据
- GSE213688 / GSM6592051_M4（Visium 乳腺癌，pathologist spot 标签，open）
- GSE213688 / GSM6592055_M8（同上）
- GSE308146（FFPE imaging-ST benchmark，TMA-level 病理注释，识别为外部验证资源；RDS 1.2GB 在本次 CPU-only pilot 未纳入主分析，见 Manuscript Limitations）

## 关键结果
- M4 marker score: ARI=-0.054, 2.096× fold-change inflation (95%CI 1.906-2.296), t 仅 1.087×
- M8 deconv-like: fold-change 1.097×, t 2.655×（解耦）
- 推断标签 top DE 基因 = FTL/COL1A1/APOE/CD74（基质/免疫），"测错对象"
- 边界宽度 2→8：M4 ARI 0.150→0.021
