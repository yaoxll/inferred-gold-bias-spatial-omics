# D2+B1 稿件 8 分定位定稿 — 投稿包清单与止损策略

日期：2026-12-25 ｜ 主投 **Briefings in Bioinformatics**，保底 **GigaScience**

## 一、定稿要点（三条卖点、两条禁止）

**卖点**
1. **lfc/t 解耦跨平台复现**：Visium（3 切片，GSE213688）与 CosMx（GSE303070 样本级）均复现 fold-change 与 t 统计量分离；机制忠实工具等价 t 比率 6/6 一致；meta 无统一高估倍数（lfc 全部 q > 0.34）。
2. **偏差方向由平台层级决定（可检验论断）**：spot 级混合 → 区室替换 → 高估；单细胞级误判平均进伪 bulk → 衰减（4/5 策略）。附两条可证伪预测（CosMx 聚合为 ~55 µm 伪 spot 应转向高估；Visium 去卷积为单细胞应降低高估）。
3. **技术批次量化**：GSE303070 上皮 PanCK 方差 η²(Sample_Slide)=0.788 vs η²(Sample_type)=0.081，V1/V2 漂移 5.76×，同片 T/N 方向翻转。

**禁止（Reviewer 防御线）**
- ❌ 不声称实例反转（临床锚点不可重分析，已在 Results/Discussion 明写）。
- ❌ 不声称细胞级金标验证（*FXYD5* 在 0/352 FOV 缺失，原细胞级规则不可实施；审计的是 5 个可实施替代规则）。
- ❌ 不把 N 组（8 例正常结肠黏膜）称为"肿瘤旁正常"；NC 伪重复已单独排除。

## 二、交付文件清单

| 文件 | 内容 |
|---|---|
| `Manuscript.md` | 英文定稿：正文 **4,886 词**；Abstract 378 词；6 主图；三项 limitation + Methods 细节 + Data availability + 作者贡献/基金/伦理/COI/AI 披露 |
| `submission/Cover_letter_BIB.md` | BIB 投稿信（含 AI 使用披露、ORCID 提示、三条卖点与两条禁止） |
| `submission/GigaScience_structured_abstract.md` | GigaScience 保底用结构化摘要（**恰好 250 词**，3 段，9 关键词） |
| `submission/Journal_requirements_check.md` | 两刊官方格式核对表（字数/图数/数据声明/伦理/AI/ORCID/费用） |
| `submission/Submission_checklist.md` | 本清单 |
| `submission/publish_code.sh` + `LICENSE` | 一键公开代码仓库脚本（MIT） |
| `supplementary/S1_Supplementary_Methods_and_QC.md` | S1 / Supplementary Table S1：原文依据逐句、QC、5 策略定义与全表、η² 全表、23 样本清单 |
| `supplementary/S2_Table_S2_GSE303070_celllevel_audit.xlsx` | S2：5 策略审计、混淆矩阵、逐样本推断比例、FXYD5 面板检查 |
| `supplementary/S3_Table_S3_GSE303070_batch_effect.xlsx` | S3：η²、同片 T/N、V1/V2 漂移 |
| `supplementary/S4_Table_S4_GSE303070_pseudobulk_DE.xlsx` | S4：真金标伪 bulk DE、top30、样本清单 |
| `supplementary/S5_Table_S5_tool_equiv_and_meta.xlsx` | S5：工具等价 + DerSimonian–Laird meta |
| `figures/fig1..fig6/output/figN.{pdf,png}` | 6 张彩色浅底主图，PDF+PNG 双格式 |

Supplementary 编号 **S1–S5 连续无缺号**，与 `Manuscript.md` 的 Supplementary information 及正文引用一一对应。

## 三、Data availability / 作者贡献 / 利益冲突 / 伦理（可直接粘贴至投稿系统）

- **Data availability:** GSE213688 (M4 = GSM6592051, M8 = GSM6592055, M2 = GSM6592049, M11 = GSM6592058), https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE213688 ; GSE303070 (DOI 10.64898/2025.12.09.693138v1), https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE303070 ; GSE308146 (identified, not used), https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE308146 ; code and derived matrices at https://github.com/yaoxll/inferred-gold-bias-spatial-omics (commit `9a44483240e3acd51d8a2a2140eae1d912a8d8a0`, MIT).
- **Authors' contributions:** 按 CRediT 角色填写（Conceptualization / Methodology / Software / Formal analysis / Investigation / Data curation / Visualization / Writing – original draft / Writing – review & editing），见 `Manuscript.md` 占位段。
- **Competing interests:** The authors declare no competing interests.
- **Ethics:** Not applicable — secondary analysis of de-identified, open-access GEO datasets; no ethics approval required; source studies obtained their own approvals.
- **AI disclosure:** Generative AI assisted with drafting and code development; all analyses were executed and verified by the authors; no AI tool is listed as an author.

## 四、投稿前人工动作清单（1/3 已完成）

1. ✅ **GitHub 公开代码仓库已完成**：https://github.com/yaoxll/inferred-gold-bias-spatial-omics （MIT，commit `9a44483240e3acd51d8a2a2140eae1d912a8d8a0`）；`Manuscript.md` 与投稿系统的 Data availability 已回填真实链接与 commit hash，不再含 `PENDING_*` 占位符。若后续本地有新提交，重新推送后同步更新 Data availability 中的 commit hash 即可。
2. 填写作者姓名、单位、通讯邮箱、ORCID、CRediT 贡献与基金信息（或填"无专项资助"）。
3. BIB 初投为 Format-Free；转投 GigaScience 时替换 250 词结构化摘要、补 `Availability of source code and requirements` 与 6 张图的 alt text，按 85/170 mm 复核图尺寸。

## 五、止损路径

- **BIB 被拒 → 改投 GigaScience**：按审稿意见做文字/格式修订与补充声明，**不重跑新分析**；替换结构化摘要并补齐开源材料要求。
- **审稿人要求补细胞级金标验证 → 如实回应**：说明 *FXYD5* 在 CosMx 面板 0/352 FOV 缺失、原 *FXYD5*⁺/*PIGR*low 规则不可实施，细胞级标签为表达推断（作者自称 predicted），强行补做会构成循环论证；保留 GSE303070 仅作样本级真金标与技术批次量化基准，并在 limitation 中显式声明不声称复现原文细胞级偏差。
- **编辑以"纯原创研究不在 BIB 范围"退稿**：引用 BIB About 页"publishes reviews, new methods, case studies"及 Format-Free 政策申诉一次；若仍退，直转 GigaScience。
