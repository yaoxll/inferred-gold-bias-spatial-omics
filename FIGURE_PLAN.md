# 图集规划（中文，Phase 1）— 方法学短文

**论文定位**：推断金标偏差的量化特征 + log2FC/t 统计量分离 + 跨数据集验证
**非定位**：不与 PMC13642305 / bioRxiv 2026.11.25.769142 抢"审计竞品"；我们贡献的是**方法学机制特征**（偏差方向依赖方法×数据集×统计量）。

## Fig 1 — Inferred-gold bias is method- and dataset-dependent
- 论断：推断标签与病理标签的一致性(ARI)及效应量偏差方向随推断方法和数据集而变，不是单向高估。
- 面板 A：热图 ARI（行=4方法×2-3数据集，列=数据集）—— 用真实 core_bias_matrix.csv
- 面板 B：lfc_ratio 点图（color by method, shape by dataset）—— 展示 M4 marker 2.10× vs M8 marker 0.72× 的方向反转
- 面板 C：t_ratio 点图 —— 展示与 lfc_ratio 的解耦
- 数据：manuscript/data/core_bias_matrix.csv
- 图型：热图 + 点图（非柱状图）；白底彩色，色盲安全
- 工作量：0.5天

## Fig 2 — Decoupling of fold-change inflation from test-statistic inflation
- 论断：log2FC 高估与 t 统计量高估是**两个独立维度**（M4 marker: lfc 2.10×/t 1.09×；M8 deconv: lfc 1.10×/t 2.65×）。
- 面板 A：散点图 x=lfc_ratio, y=t_ratio，每点=方法×数据集，标注象限
- 面板 B：M4 marker 与 M8 deconv 的 top DE 基因 |log2FC| vs |t| 分布对比（小提琴/箱线）
- 数据：core_bias_matrix.csv + 重新计算的基因级分布
- 图型：散点 + 小提琴
- 工作量：0.5天

## Fig 3 — Inferred labels measure the wrong compartment (spatial + gene identity)
- 论断：推断标签的"肿瘤标志物"富集于基质/免疫基因（测错对象），而非放大真实肿瘤效应。
- 面板 A：M4 空间图 —— 病理标签 vs marker 推断标签（组织切片坐标散点，真实 coords）
- 面板 B：混淆矩阵（病理×推断）
- 面板 C：top DE 基因按功能类别（epi/immune/stroma/ribo/mito）堆叠比例 —— 用真实基因注释
- 数据：GSE213688_M4 coords/gold + b1_reversal_genes.csv + 重新计算
- 图型：空间散点 + 热图 + 堆叠条
- 工作量：1天

## Fig 4 — Boundary width and marker-set sensitivity
- 论断：边界带宽度改变 ARI（M4 单调下降）；marker set 大小对偏差影响小（core vs broad 结果一致）。
- 面板 A：边界宽度 vs ARI 折线（M4/M8）
- 面板 B：marker set 敏感性（core vs broad 的 lfc_ratio 对比，散点/斜率图）
- 数据：boundary_width_ari.csv + core_bias_matrix.csv
- 图型：折线 + 斜率图
- 工作量：0.5天

## 统一规范
- 白底、彩色（色盲安全：蓝/橙/绿/紫），无深色模式
- 图内文字全英文（GR13）；刻度8/轴标签9/面板标签9粗/注释7pt
- 每图 PDF(矢量≥300dpi) + PNG(≥300dpi) 双格式（GR12）
- 每图 code/ 在 raw_data 上可复现 output/（GR3）
- 图注英文写 manuscript/figure_legends.md
