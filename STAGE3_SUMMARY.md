# D2+B1 稿 10+ 补强 — 三阶段结果与止损判断（中文）

**日期**：2026-12-21  **周期**：2-4 月任务，本次以最小可行规模完成

## 阶段1：数据集扩展 — 部分达标（M2 补齐，仍触发止损条件1）
- ✅ GSE213688 M4/M8 完整（已有）
- ✅ **M2（GSM6592049）已补齐**：pardl 24/30 parts + 串行补洞 6 片（256KB Range + 退避重试），成功组装 7849573B HDF5 VALID，1848 spots；三件套（h5 + positions + 病理注释）齐全，已纳入 core analysis 与 meta-analysis。**分析切片数从 2 → 3**
- ❌ M11（GSM6592058）：HEAD 503，未开始
- ⚠️ GSE303070 CosMx：metadata 30/109 parts（57MB），停下载避免 503
- ⚠️ GSE308146 TMA-level RDS：28 parts/16MB of 1.2GB，pyreadr 可用但文件不完整
- **诚实标注**：M2/M4/M8 是 GSE213688 的 3 个切片（1 个独立 GSE），不是"3 独立 GSE"。独立 GSE 数最多 3（GSE213688 + GSE303070 + GSE308146），且后两者 incomplete。
- **触发止损条件1**（独立 GSE 仍不足）：凑不齐≥4独立GSE → 降级 8-10 分发表（BIB/GigaScience）。M2 补齐强化了"方法×组织交互"的证据（3 切片方向各不相同），但未改变独立 GSE 不足的止损判定。

## 阶段2：真工具验证 — 基本达标（含 M2）
- InferCNV 等价（Python 滑窗 CNV 评分 + 参照中心化，非 R infercnv）：M4 lfc 0.955/t 0.843；M8 lfc 1.374/t 1.501；M2 lfc 0.976/t 1.303
- NNLS 去卷积（cell2location/RCTD 概念，cell2location 原生安装被安全策略拦截）：M4 lfc 1.081/t 0.807；M8 lfc 1.051/t 2.398；M2 lfc 1.092/t 1.552
- 与代理方法方向一致性（3 切片 × 2 工具 = 6 组）：**t 比率 6/6 一致，lfc 比率 4/6 一致**。两处 lfc 例外：M4 nnls（1.081 vs 0.771，均接近1，弱效应）；**M2 infercnv 等价 0.976 vs proxy 2.906（真实分歧——轻量 CNA 代理在 M2 高估了 lfc，机制忠实的 CNV 实现没有）**
- **不触发重写定位止损**：t 统计量解耦跨实现稳健；lfc 代理比率降为"假设生成"级别，已在稿件与 xlsx 如实标注

## 阶段3：临床锚点+meta — 部分达标（触发止损条件3）
- 临床锚点找到：①Zenodo 23487654（2026-10，用 GSE213688 做 transcriptomically-defined cold regions 结论，Zenodo 通道不可达无法下载重分析）；②PMID 40897851（npj Digit Med 2025，CNV inference + deconvolution 划分 tumor/non-tumor，数据集未确认含 GSE213688）
- **无可用实例反转** → 触发止损条件3：8 分方法学短文
- Meta 分析（DerSimonian-Laird 随机效应 + BH，3 切片）：lfc_ratio 所有方法合并 CI 跨 1、BH 后 q>0.34 全不显著；**t_ratio 的 marker 方法合并 1.41×（95%CI 1.005–1.97，p=0.047）未校正边缘显著，BH 后 q=0.29 不显著**；τ² 达 0.29–0.31 反映方向反转
- **诚实解读**：无统一高估倍数；t 统计量膨胀有边缘信号但不稳健，异质性本身是发现

## 综合止损判断
- 触发条件1（独立GSE不足）+ 条件3（无实例反转）
- 条件2（真工具推翻代理）未触发
- **最终定位**：降级为 8 分方法学短文，目标 **Briefings in Bioinformatics / GigaScience**，不冲 Genome Biology/Nature Communications
- 稿件定位调整：强调"偏差结构特征学"而非"强效应量+临床反转"；meta 阴性结果是核心证据（无统一倍数）

## 交付物
- dataset_expansion_log.csv（三阶段数据状态）
- d2_stage3_real_tool_comparison.xlsx（proxy_vs_real / real_tools / meta_random_effects 三表）
- manuscript/code/{real_tools.py, meta_analysis.py} + data/*.csv
- Manuscript.md 更新（补 real-tool + meta + 修订定位）
- Fig5（真工具对比 + meta 森林图）
