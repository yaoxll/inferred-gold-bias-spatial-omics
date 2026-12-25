# GSE303070 T/N 标签来源核查与 PanCK 反常解释

> 核查日期：2026-12-25 ｜ 数据：`GSE303070_All_cells_metadata.csv.gz`（846,469 细胞）+ `GSE303070_series_matrix.txt.gz` + 关联预印本全文（DOI `10.64898/2025.12.09.693138v1`）
> 复现脚本：`manuscript/code/check_gse303070_labels.py`；完整统计输出：`manuscript_data/gse303070_label_check_stats.txt`

## 结论速览

| 问题 | 结论 |
|---|---|
| 1. T/N 标签来源 | **病理/临床来源（pathologist annotation + H&E morphology + 手术标本临床分类 + WES 突变佐证）**，**不是** PanCK threshold，也**不是**表达聚类。但该标签是**样本级**真金标；细胞级 malignant vs normal epithelium 由 *FXYD5/PIGR* 表达推断，属推断金标 |
| 2. PanCK N>T 反转原因 | **主因 A（slide/run/V1–V2 panel 与 IF 蛋白定量技术差异 + 样本未随机跨片造成 Simpson 悖论）**，叠加正常黏膜上皮 PanCK 本就高于去分化肿瘤上皮的**次要生物学成分**；**排除 B（标签定义问题）** |
| 3. 可否作真金标验证集 | **条件性 YES**：仅可作**样本级 T/N 真金标**验证集；**不可**作细胞级肿瘤上皮 vs 正常上皮真金标，**不可**用 PanCK 作 T/N 分割或金标代理 |

---

## 1. T/N 标签来源：原文依据

### 1.1 GEO 层面

- Series：`GSE303070`，*"A spatial atlas of colorectal cancer reveals the influence of stromal niches on tumour differentiation"*，Public on Dec 09 2025，平台 GPL33484（CosMx SMI，~1,000 gene panel）。
- `!Series_summary` 原句：
  > "we profiled the expression of ~1,000 genes in 846,469 cells from 23 tumour and normal tissue samples using the CosMx Spatial Molecular Imager (SMI)."
- `!Sample_characteristics_ch1` 全部键：`tissue`（唯一值 `Colon tumour,FFPE`）、`donor`、`Sex`、`age at diagnosis`、`primary tumour location`、`total cells`、`mmr status`、`sidedness`。**GEO 样本特征中没有单独的 T/N 字段，也没有任何 PanCK 阈值或聚类派生字段**；T/N 体现在 `!Sample_title` / `!Sample_source_name_ch1` 的前缀（如 `74T-10501A`、`118N-148191A`、`NC-120131`）以及补充表 `GSE303070_All_cells_metadata.csv.gz` 的 `Sample_type` 列（T/N）。
- `Series_supplementary_file` 仅 3 个：`GSE303070_All_cells_metadata.csv.gz`、`GSE303070_Processed.tar.gz`、`GSE303070_Raw.tar.gz`。

### 1.2 论文 Methods / Results 原句（DOI 10.64898/2025.12.09.693138v1）

**（a）样本来源为临床手术标本与病理学家组织病理学注释：**

> "Tissue specimens were obtained following surgery from treatment naïve patients at Cabrini Hospital, Malvern, Australia."（Methods 4.1 Patient tissue samples）

> "Stage III and IV primary colorectal tumours from 15 patients and normal colonic mucosal samples from 8 patients were included in the study."（Methods 4.1）

> "Core placement was guided by the histopathological annotation of tissue blocks, excluding overly necrotic areas, as defined by an expert anatomical pathologist (Dr David Nickless)."（Methods）

> "To aid in field of view (FOV) placement, the first and last slide in each series of sequential sections was stained with haematoxylin and eosin (H&E) and digitised at 40X magnification on the Aperio AT slide scanner."（Methods）

> "Whole exome sequencing performed on adjacent primary tissue or organoids generated from this tissue confirmed the tumour specimens contained key driver mutations typically found in CRC Engel & others, 2022 (Table S1)."（Results 2.1）

> "The normal mucosa was typified by a monolayer of columnar epithelium spatially organised into ordered colonic crypts, flanked by stromal and immune populations (Figure 1e left)."（Results 2.1）

**（b）PanCK 的用途是细胞分割与上皮标记验证，不是 T/N 定义：**

> "Cell segmentation was performed using IF cell membrane and morphology marker proteins DAPI, cell segmentation marker CD298/B2M, PanCK and CD45 (all slides), CD3 (slides 1-3) and CD68 (slides 5-9)."（Methods）

> "These populations were additionally marked by the immunofluorescence for protein markers PanCK (epithelial), CD45/CD3 (immune/T cells) and CD68 (myeloid) populations (Figure S4)."（Results）

> "To verify our annotations, we looked at additional sources including the human primary cell atlas … cell type marker genes … and mean IF from protein markers recorded by the CosMx machine (Figure S4, V1), all of which largely concurred with MMR atlas mid-level annotations."（Methods）

全文 Methods/Results **未出现**任何 PanCK 阈值化（thresholding）定义 T/N 的描述。细胞类型注释为参考 Pelka MMR atlas 的 `singleR` 自动注释 + marker/IF 验证，9 个 niche 由 Seurat `BuildNicheAssay`（k=50 近邻 + k-means, k=9）后按细胞组成手动命名，**均与 T/N 标签定义无关**。

**（c）关键的金标层级区分：细胞级恶性/正常上皮是表达推断金标：**

> "We exploited our findings that *FXYD5* expression is high in tumour ECs and PIGR expression is high in normal ECs to define different EC populations."（Results 2.9）

> "Once again utilising single cell data from the MMR atlas we defined tumour ECs as *FXYD5+ PIGR* low and normal ECs as *FXYD5- PIGR* high."（Results 2.9）

> "ECs from matched tumour and normal samples from the MMR atlas were annotated as 'predicted tumour' if they had any detectable *FXYD5* and 'predicted normal' if normalised *PIGR* (seurat lognorm counts) were > 1. Cells that contained both markers or where neither marker was detected were dropped."（Methods 4.11）

**判定**：样本级 T/N = 病理/临床真金标（15 primary tumour / 8 normal colon）；细胞级 tumour EC vs normal EC = 表达推断金标（*FXYD5+/PIGR*low vs *FXYD5−/PIGR*high），且作者自己称之为 "predicted tumour / predicted normal"。两者不可混用。

---

## 2. PanCK N>T 反常：机制判定

### 2.1 现象复现（本地 846,469 细胞）

| 范围 | T 中位 | N 中位 | T/N | AUC(T>N) | Mann-Whitney p |
|---|---|---|---|---|---|
| 全部细胞 `Mean.PanCK` | 214 | 389 | 0.550 | — | ≈0 |
| `Epi`（`Manual_toplevel_pred=='Epi'`） | 243 | 708 | **0.343** | **0.270** | ≈0 |
| Epi `Max.PanCK` | 1,234 | 2,372 | 0.520 | 0.361 | ≈0 |

Epi 中位 `Mean.PanCK` 呈 N≈2.9×T，与"肿瘤应该 PanCK 更高"的直觉相反。但分层后该反转**不稳定、随技术批次翻转**。

### 2.2 排除 B（标签定义问题）

T/N 来自手术标本临床类型 + 病理学家对组织块的组织病理学注释 + H&E 辅助 FOV 放置 + WES 驱动突变确认（第 1 节原句），PanCK 仅参与细胞分割与上皮验证。因此 **PanCK N>T 不是由"用 PanCK 阈值定义肿瘤"造成的循环定义**，B 不成立。

### 2.3 主因 A：slide/run 与 IF 蛋白定量技术效应（决定性证据）

**（1）方差分解：技术批次解释 ~79% 方差，T/N 仅 8%**（因变量 `log1p(Mean.PanCK)`，Epi 子集，η²）：

| 分组因素 | η² |
|---|---|
| `Sample_Slide`（样本×载片组合） | **0.7878** |
| `Slide_short`（9 张载片） | 0.7243 |
| `Donor` | 0.6182 |
| `PanelVer`（V1 / V2） | 0.4006 |
| **`Sample_type`（T / N）** | **0.0811** |

**（2）V1 vs V2 技术漂移 5.76×**：Epi `Mean.PanCK` 中位 V1=1,210 vs V2=210（Mann-Whitney p≈0）。论文原文佐证：
> "Two versions of the 1000-plex gene panels were used across the dataset: Version 1 (V1) was employed under the Nanostring Technology Access Program (slides 1–5), while Version 2 (V2) was utilized at the Central Facility for Genomics, Griffith University (slides 6–9) (Table S15)."
> "As this atlas was compiled over multiple CosMx runs (Figure S17a), there were changes to probes (Table S15) and the resolution of the CosMx imager (Figure S17b), which made integration of data challenging."
> "Samples were not randomised across slides."（Methods 4.7）

**（3）分层后 N>T 反转消失甚至方向翻转**（Epi `Mean.PanCK`）：

| 层 | nT | nN | T 中位 | N 中位 | T/N | AUC(T>N) |
|---|---|---|---|---|---|---|
| V1 | 58,461 | 40,343 | 1,285 | 1,184 | **1.085** | 0.464 |
| V2 | 129,362 | 21,798 | 194 | 330 | 0.588 | 0.279 |
| V2（排除 NC 对照） | 129,362 | 17,555 | 194 | 350 | 0.554 | 0.229 |

**（4）同一载片内 T vs N 方向随片翻转**（Epi，混合 T/N 的 5 张片）：

| Slide | Panel | nT | nN | T 中位 | N 中位 | T/N | AUC(T>N) |
|---|---|---|---|---|---|---|---|
| 4 | V1 | 15,441 | 7,633 | **4,893** | 3,437 | **1.424** | **0.669** |
| 5 | V1 | 13,330 | 8,600 | 3,876 | 4,498.5 | 0.862 | 0.435 |
| 7 | V2 | 35,142 | 5,471 | 179 | 400 | 0.448 | 0.198 |
| 8 | V2 | 35,983 | 15,593 | 154 | 314 | 0.490 | 0.132 |
| 9 | V2 | 22,718 | 734 | 178 | 417.5 | 0.426 | 0.079 |

- 全局 N>T 是 **Simpson 悖论**：V1 仅含 T 的 slides 1–2 PanCK 偏低（Epi 中位 220 / 658），V1 仅含 N 的 slide 3 偏中高（818），V1 混合 slides 4–5 两者同时飙升至 3,437–4,893；V2 全部回到 150–420 区间。
- 配对供体（同 Donor，不同 slide）8 例中 2 例 T>N（Donor64 1.2×，Donor73 4.5×），6 例 T<N（0.2–0.5×）；其中 Donor142 的 N 只在 V1 slides 4/5（中位 4,015）、T 只在 V2 slide 9（177），Donor73 的 T 在 slides 4/5（4,687）、N 在 slide 3/5（1,038）——供体效应完全被载片/批次效应裹挟。
- IF 蛋白强度与共享技术协变量强相关：Spearman(`Mean.PanCK`, `Mean.MembraneStain_B2M`/`Mean.MembraneStain`) = **0.685**，`nCount_RNA` = 0.265，`Area` = 0.233，`Mean.DAPI` = 0.229；文中亦说明成像仪分辨率、探针集、负探针背景在 slides 4/5 最严重、细胞大小与探针检出数相关。PanCK 原始荧光强度未做跨片标准化（原文未见 protein quantification normalization 描述），故其绝对值是**半定量 IF 曝光/分割量的函数**。

### 2.4 次要生物学成分

在 V2（技术漂移较小的 4 张片，7/8/9 均为混合片）内，N 组 Epi PanCK 一致约为 T 组的 1.7–2.3×（AUC 0.079–0.198）。这与组织学预期一致：N 组是**结构完整的正常结肠隐窝单层柱状上皮**（高极化、PanCK 强且均一），T 组为 III/IV 期浸润性癌，含去分化/EMT 肿瘤上皮，PanCK 可下调。但这属于 PanCK 作为**上皮分化标志物**的预期差异，不能反推为 T/N 标签定义，也不能将其当作稳定的肿瘤判别信号（V1 slide 4 即翻转为 T>N 1.42×）。

### 2.5 PanCK 分布是否双峰

对 `Epi` 细胞的 `log1p(Mean.PanCK)` 做 1/2/3 分量高斯混合（BIC 选择，各 60,000 子采样）：

| 组 | ΔBIC(2−1) | 分量均值（回变换为 Mean.PanCK） | 权重 |
|---|---|---|---|
| T 全部 | **−22,082** | 206 / 3,672 | 0.175 / 0.825 |
| N 全部 | **−2,543** | 481 / 3,270 | 0.277 / 0.723 |
| T_V1 | −18,450 | 348 / 4,562 | 0.446 / 0.554 |
| N_V1 | −629 | 1,070 / 5,537 | 0.155 / 0.845 |
| T_V2 | −3,965 | 185 / 233 | 0.355 / 0.645 |
| N_V2 | −1,100 | 231 / 366 | 0.337 / 0.663 |

**有统计意义上的双峰，但不是 T/N 特异的双峰**：T 与 N 的峰位高度重叠（低峰 206 vs 481，高峰 3,672 vs 3,270），且 V2 内两峰仅相差 48–135 强度单位；双峰主要由 V1 高 IF 强度亚群与 slides 4/5 的超高曝光驱动（V1 两峰相差 4,214–4,467，V2 仅 48–135）。因此不能用 PanCK 双峰阈值切分肿瘤与正常上皮。

### 2.6 机制判定

**A 为主 + 少量真实生物学差异，B 排除**：`PanCK N>T` 主要是**未跨片标准化的 IF 蛋白定量 × V1/V2 panel × 样本-载片非随机分配**（η²=0.788 vs T/N 0.081）在全局 pooled 比较下产生的 Simpson 悖论；V2 混合片内稳定的 N≈2×T 反映正常隐窝上皮与去分化肿瘤上皮的分化差异，但幅度远小于技术漂移且方向可逆。

---

## 3. N 组样本的具体构成

本地 `Sample_type=='N'` 共 **244,203 细胞**（8 个患者来源 + 1 个重复对照）：

| 类别 | 供体 / 标签 | 样本（载片） | Epi 细胞数 | Epi PanCK 中位 |
|---|---|---|---|---|
| 患者正常结肠黏膜（8 例） | Donor170 | 170N（slide 3） | 5,810 | 811.5 |
| | Donor64 | 64N（slide 3） | 4,684 | 540.0 |
| | Donor73 | 73N（slides 3,5） | 10,677 | 见分样 |
| | Donor7 | 7N（slide 3） | 5,730 | 882.0 |
| | Donor142 | 142N（slides 4,5） | 13,442 | 见分样 |
| | Donor280 | 280N（slide 7） | 3,754 | 460.0 |
| | Donor118 | 118N（slide 8） | 5,727 | 361.0 |
| | Donor278 | 278N（slide 8） | 8,074 | 309.0 |
| 重复正常阴性对照（NC） | DonorC | NC（slides 7,8,9） | 4,243 | **191.0** |

- 论文方法只写 "normal colonic mucosal samples from 8 patients" 与 "These samples were obtained from different regions within the colon from patients with a variety of clinical characteristics (Table S1)"；**未明确说明是否为"肿瘤旁正常（adjacent normal）"**，形态学描述为有序结肠隐窝的单层柱状上皮（"normal mucosa was typified by a monolayer of columnar epithelium spatially organised into ordered colonic crypts"）。因此应表述为"正常结肠黏膜（患者来源）"，不擅自标注为肿瘤旁正常。
- `NC` 的原文定义见 Figure 3b 图注：**"Niche composition of tumour and normal samples including a repeated normal negative control (NC)."** 即同一正常阴性对照在 slides 7/8/9 重复上样；其 Epi PanCK 中位 191 明显低于其余 N 组 783，会稀释 V2 的 N>T 幅度（排除 NC 后 V2 N/T 从 0.588 降至 0.554，AUC 0.279→0.229）。做 T/N 对照分析时**必须排除 NC 重复对照，避免伪重复**。

---

## 4. 是否可作真金标验证集：**条件性 YES**

### ✅ 允许用途（真金标成立的范围）

1. **样本级 T/N 区室真金标验证**：15 primary tumour vs 8 normal colon 来自临床手术 + 病理学家组织病理学注释 + H&E + WES 驱动突变确认，可作为**样本/区室级**肿瘤 vs 正常真金标，验证空间域检测或偏差结构在**跨癌种（CRC vs 前述队列）、跨平台（CosMx SMI vs Xenium/Visium）、跨组织（结肠黏膜隐窝 vs 肿瘤浸润前线）**的泛化性。
2. **技术协变量 / 批次混杂效应的量化基准**：因 IF 蛋白强度与 T/N 标签解耦且样本未随机跨片，该数据集可作为"**技术批次可压倒生物学标签**"的真实案例，直接支撑我们稿件中"方法×组织×统计量交互、不存在统一高估倍数"的论断（η²=0.788 vs 0.081；同片方向翻转 0.079–0.669）。
3. **表达层面肿瘤/正常上皮分化的独立生物学对照**：用 *FXYD5/PIGR* 或 WES 突变状态做**辅助佐证**（而非金标），检查 log2FC 与 t 统计量解耦是否在 CRC 中复现。
4. **跨片/跨 panel 稳健性压力测试**：在严格去除 NC 重复、按 `PanelVer` 分层、按 `Slide_short` 固定效应或配对设计的条件下，检验方法偏差是否仍存在。

### ❌ 禁止用途（真金标不成立的范围）

1. **不可作细胞级 malignant vs normal epithelium 的真金标**：细胞级恶性判定来自 *FXYD5+/PIGR*low 表达推断（作者自称 "predicted tumour/normal"），若用它评价基于表达的差异/域检测/偏差结构，会构成**循环论证**；只能作为推断金标与临床样本级标签交叉验证。
2. **不可用 PanCK 作 T/N 分割、阈值或金标代理**：PanCK 是上皮/细胞分割标记，N>T 由技术批次主导且方向可逆，双峰不对应 T/N。
3. **不可 pooled 比较 T vs N 的 IF 蛋白强度或任何依赖原始 PanCK 绝对值的指标**：必须按 `Slide_short`/`PanelVer` 分层或标准化，并排除 NC 重复对照。
4. **不可把 N 组笼统称为"肿瘤旁正常"**：原文仅写正常结肠黏膜，未说明与肿瘤的解剖邻接关系。

### 建议在稿件中的措辞

> "GSE303070 provides pathologist- and clinically-anchored **sample-level** tumour/normal labels (15 primary CRC tumours and 8 normal colonic mucosae, with WES-confirmed driver mutations), but its cell-level tumour-versus-normal epithelial calls are expression-derived (*FXYD5*⁺/*PIGR*low) and its PanCK immunofluorescence intensity is dominated by slide/run effects (η² = 0.788 vs 0.081 for sample type). We therefore use GSE303070 strictly as a **sample-level** true-label validation cohort and as a technical-confounding benchmark, not as a cell-level malignant-epithelium gold standard."

---

## 5. 来源与复现

- GEO：`https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE303070`；series matrix 本地副本 `manuscript_data/GSE303070_series_matrix.txt.gz`。
- 预印本：*"A spatial atlas of colorectal cancer reveals the influence of stromal niches on tumour differentiation"*，DOI `10.64898/2025.12.09.693138v1`；全文 HTML 抓取文本 `manuscript_data/gse303070_preprint.txt`（WebFetch 渲染版原文引用已逐句核对）。
- 原始表：`manuscript_data/GSE303070_All_cells_metadata.csv.gz`（57,049,910 B，846,469 行 × 60 列）。
- 统计复现：`/e/Anaconda/python.exe manuscript/code/check_gse303070_labels.py`；输出 `manuscript_data/gse303070_label_check_stats.txt`。
