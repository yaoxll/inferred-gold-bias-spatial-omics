# 投稿策略（中文）

## 一句话定位
**不是**"又一个审计/竞品论文"，而是"推断金标偏差的量化特征学"：证明偏差方向依赖**推断方法×组织×统计量**，log2FC 与 t 统计量可解耦，且推断标签测的是"错误区室"。

## 目标期刊（2026-12-25 最终定稿，8 分定位）
1. **Briefings in Bioinformatics**（主投）：方法学比较/问题求解型，Format-Free，正文 4,886 词、6 主图、5 个连续编号 Supplementary。
2. **GigaScience**（保底）：Technical Note / Research，250 词结构化摘要、开源代码 MIT、GigaDB/软件快照。

> 历史记录：Genome Biology / Nature Communications 冲刺已因"无实例反转 + 独立 GSE 数不足"止损放弃（见 STAGE3_SUMMARY.md）；后经 GSE303070 样本级验证补齐第 2 个独立 GSE，但明确不声称实例反转与细胞级金标验证，故维持 8 分定位。详见 `submission/Submission_checklist.md`。

## 与竞品的差异化（投稿信核心）
- PMC13642305（CNA benchmark）：做**分类准确率**（F1/MCC/ARI），我们做**效应量偏差结构**（fold-change vs t 解耦），互补非竞争。
- bioRxiv 2026.11.25.769142（CRC H&E-anchored）：做**特定指标（immune exclusion）3-5×高估+结论翻转**，我们做**跨方法×跨统计量的偏差方向反转**，且明确"测错对象"机制。
- 我们的新增量：三模式概念框架（compartment substitution / variance inflation / attenuation）+ 双比率诊断法 + 边界宽度敏感性。

## 关键卖点
1. **反直觉**：marker score 在 M4 高估 2.10× 但 t 只高估 1.09×；deconv 在 M8 相反（1.10× vs 2.65×）——"inflation"不是单一标量。
2. **机制清晰**：top DE 基因是 FTL/COL1A1/APOE/CD74（基质/免疫），解释"为什么高估"=测错区室，不是放大效应。
3. **可视化强**：Fig3 空间图直观显示 412 个病理正常 spot 被推断为肿瘤。
4. **实用**：四步诊断流程，无需训练模型，CPU 可跑。

## 风险与应对
- **2 数据集 vs 3**：用户要求 3 数据集。GSE308146（TMA-level 病理注释）已识别但 RDS 1.2GB 在 CPU-only/通道受限下未完成；M2 表达矩阵下载遇代理截断。应对：文中如实标注为 limitation，并把 GSE308146 列为"external validation resource identified"。若编辑要求，可在修回时补。
- **竞品密度高**：必须在 cover letter 明确"我们不与竞品竞争准确率，而是补偏差结构"；Introduction 已做。
- **ARI 负值的解释**：M4 的 90% spot 被判肿瘤导致类别不平衡，已在 limitation 说明。

## Cover letter 草稿（英文，要点）
> We submit a methodological short report characterizing a previously under-appreciated property of inferred gold standards in spatial transcriptomics: the bias is not a single inflation factor but a method-, tissue-, and statistic-dependent phenomenon. Using two pathologist-annotated Visium breast cancer sections, we show that fold-change inflation and test-statistic inflation decouple, and that inferred labels surface stromal/immune genes rather than amplifying tumor biology. This complements recent CNA-inference benchmarks and histology-anchored studies by providing a quantitative diagnostic framework applicable to any ST study lacking pathology ground truth.

## 作者贡献/数据可用性（最终版见 submission/Submission_checklist.md）
- 数据：GSE213688（M4/M8/M2/M11）、GSE303070（样本级真金标+批次量化）、GSE308146（识别未用），全部 GEO open access。
- 代码：manuscript/code + figures/figX/code（Git 提交，MIT licence）。
- 所有数值来自真实计算，bootstrap 1000 次，seed=100。
