# GSE303070 预处理与对齐 QC

> 日期：2026-12-25 ｜ 范围：仅样本级 T/N 验证，不把细胞级标签当金标
> 代码：`manuscript/code/export_gse303070_rds.R`（RDS→平坦表 I/O）、`manuscript/code/gse303070_preprocess_qc.py`（对齐校验）

## 1. 解压与 RDS 读取

| 项目 | 结果 |
|---|---|
| 压缩包 | `manuscript_data/GSE303070_Processed.tar.gz`，1,925,123,033 B，tar 校验通过 |
| 成员 | `Processed/*.rds` 共 **352 个**（tar 353 条含 1 个目录条目），解压后 1.958 GB |
| 对象结构 | `class(Seurat)`、`isS4=TRUE`；`Assay5` 名为 **`Nanostring`**（不是 `RNA`），槽位为 `@layers$counts`（`dgCMatrix`），features 1,207（V2）/979（V1） |
| 关键纠正 | 本机 **SeuratObject 已安装**（`readRDS` 自动加载），此前"SeuratObject 缺包 / `dim()` 段错误"系误判；正确访问路径为 `x@assays[["Nanostring"]]@layers$counts` + `rownames(x@assays[["Nanostring"]]@features)` |
| 去重 | 早前格式测试在 `GSE303070_rds/` 根目录遗留 2 个副本（4,017 cells），导出时限定 `Processed/` 目录，避免重复计数 |
| 基因合集 | **1,322 个基因**（V1/V2 panel union；按基因名累加，非位置索引） |

## 2. 细胞与 metadata 对齐

| 校验项 | 结果 |
|---|---|
| RDS 导出细胞数 | **846,469** |
| metadata 细胞数 | **846,469**（`GSE303070_All_cells_metadata.csv.gz`，60 列） |
| `Barcode` 交集 | **846,469 / 846,469（100%）**，双向 0 孤立 |
| `Sample_Slide` / `Sample` / `Sample_type` / `Slide_short` / `Donor` 一致性 | **全部 1.000000** |
| `nCount_RNA` 一致性（RDS `colSums(counts)` vs metadata） | **1.000000 相等**，Spearman = 1.0 |
| 表达总量守恒 | 伪bulk 总 counts = 细胞 `total_counts` 总和 = **261,622,050** |

## 3. 样本与 T/N 构成

| 层级 | 数量 | 说明 |
|---|---|---|
| FOV（RDS） | 352 | 9 张载片，V1 = slides 1–5，V2 = slides 6–9 |
| `Sample_Slide` | 31 | 样本×载片组合（含同一供体多片） |
| `Sample` 标签（含 NC） | 24 | 15 个 T + 8 个患者 N + 1 个 NC |
| **有效样本（排除 NC）** | **23** | **15 T + 8 N**，与论文 "15 primary tumours and 8 normal colon" 完全一致 |
| 细胞（T） | 602,266 | 15 个肿瘤样本 |
| 细胞（N，含 NC） | 244,203 | 其中 NC 11,625，患者正常结肠黏膜 232,578 |

配对供体（同 Donor 有 T 与 N）：Donor118、Donor64、Donor73、Donor7、Donor142、Donor170、Donor278、Donor280（共 8 对）。

## 4. NC 伪重复处理

- `NC`（DonorC）为论文 Figure 3b 图注所述 **"a repeated normal negative control (NC)"**，在 slides 7/8/9 重复上样：
  - `NC 7`：5,046 cells；`NC 8`：4,309 cells；`NC 9`：2,270 cells；合计 **11,625 cells**，4,243 个 Epi。
- 处理方式：**单独标注并从所有 N 组统计中排除**（不混入 8 例患者正常黏膜，避免伪重复与 3× 权重）。所有伪bulk DE、样本级审计、批次效应表均用 `exclude_NC=TRUE` 作为主分析；同时保留 NC 行供核查。

## 5. 细胞级推断标签所需基因覆盖核查（重要限制）

| 基因 | 352 个 FOV 中出现 | 说明 |
|---|---|---|
| `PIGR` | **352 / 352** | 论文正常 EC 定义的核心标志 |
| `FXYD5` | **0 / 352** | **CosMx 1,000-plex panel 未包含 FXYD5** |

因此论文 Methods 4.11 的细胞级规则（"predicted tumour" = 任何可检出 *FXYD5*；"predicted normal" = normalised *PIGR* > 1；双阳/双阴丢弃）**无法在 GSE303070 原样复现**。本报告与后续审计明确区分：

1. 论文规则的**可实施性核查**（结论：不可实施，因 FXYD5 缺失）；
2. 以 **PIGR-only 代理** 与 **Visium 同构的 marker/deconvolution 推断策略** 作为被审计对象（均不接触样本级 T/N 真金标），量化细胞级推断标签在样本级的偏差。

## 6. 输出文件

- `manuscript_data/gse303070_pseudobulk_rawcounts.csv`：1,322 genes × 31 `Sample_Slide`（raw counts sum）
- `manuscript_data/gse303070_cell_markers.csv`：846,469 cells × (Barcode/标签/36 个 marker 基因/total_counts/Quality)
- `manuscript_data/gse303070_rds_manifest.csv`：352 个 RDS 的细胞数、基因数、sum_counts、FXYD5/PIGR 存在性
- `manuscript_data/gse303070_sampleslide_manifest.csv`：31 个 `Sample_Slide` 的构成
