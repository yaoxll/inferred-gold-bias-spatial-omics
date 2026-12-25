# 目标期刊格式核对（BIB 主投 / GigaScience 保底）

核对日期：2026-12-25。以下条款来自 Oxford Academic 官方作者指南的公开索引正文；官网页面直接抓取被 Cloudflare 拦截（`Just a moment...`），故以搜索引擎缓存的官方页面正文为准，逐条标注证据来源与不确定性。投稿当天请再打开官网复核一次。

## 一、Briefings in Bioinformatics（主投）

官方页面：`https://academic.oup.com/bib/pages/author-guidelines`、`https://academic.oup.com/bib/pages/msprep_submission`、`https://academic.oup.com/bib/pages/About`

| 项目 | 官方要求 | 本稿状态 |
|---|---|---|
| 稿件类型 | 官方 About 页写明发表 "reviews, new methods, case studies, and opinion articles"，覆盖单细胞与空间组学；旧版 msprep_submission 页称"不发表纯原创研究"并建议 Biology Methods and Protocols，两页表述存在历史差异 | ✅ 定位为**方法学/问题求解型**（methodological research / problem-solving protocol），在 Cover letter 明确与竞品基准互补；若编辑以旧页口径退稿，按止损转 GigaScience |
| 字数 | Format-Free Submission；"strongly discourages authors from exceeding suggested word limits"；**"Manuscripts that exceed the limit by 1000 words or more are usually returned by the Editorial Office immediately"**。旧版类型表列 Problem solving protocols / Case studies **2,000–5,000 词** | ✅ 正文 **4,886 词**（不含图注、尾注与参考文献），总 5,399 词，落在 2,000–5,000 区间内 |
| 图数 | 官方索引未见硬性图数上限；建议 TIFF/EPS/JPEG、≥300 dpi、单图 ≤20 MB | ✅ 主图 **6 张**，均 PDF（矢量）+ PNG 双格式；单图最大 0.405 MB |
| Data availability | **强制**：须包含 `Data availability` 尾注、提供 accession/DOI、数据存储库须发 DOI、公开数据须在参考文献中完整引用 | ✅ 已写全 GSE213688（含 M4/M8/M2/M11 GSM）、GSE303070（含 DOI）、GSE308146；公开代码仓库已上线并回填 https://github.com/yaoxll/inferred-gold-bias-spatial-omics （commit `9a44483240e3acd51d8a2a2140eae1d912a8d8a0`，MIT）；⚠️ GigaDB/Software Heritage 快照与 DOI 仍建议投稿前补 |
| 利益冲突 | **强制**声明，未声明不送审 | ✅ `Competing interests` 已写 |
| ORCID | 投稿时**所有通讯/提交作者须提供 ORCID iD** | ⚠️ 待作者填写（投稿系统录入） |
| AI 使用披露 | **强制**：须在 **Cover letter 和 Methods/Acknowledgements 同时披露**；AI 不得列为作者 | ✅ Cover letter 与 Manuscript 的 `Use of artificial intelligence` 均已披露 |
| 投稿格式 | Format-Free（初投无需套版），Word/RTF，双倍行距；接收后套版 | ✅ Markdown 定稿后转 Word/RTF 提交 |

## 二、GigaScience（保底）

官方页面：`https://academic.oup.com/Gigascience/pages/author-guidelines`、`https://academic.oup.com/gigascience/pages/technical_note`、`https://academic.oup.com/gigascience/pages/editorial_policies_and_reporting_standards`

| 项目 | 官方要求 | 本稿状态 |
|---|---|---|
| 稿件类型 | Research / Data Note / Technical Note；Technical Note 须呈现开源软件工具或大规模数据分析方法，且须经过测试与比较 | ✅ 以 **Technical Note / Research** 转投；强调四步诊断流程、开源代码与双平台测试 |
| 字数 | Findings 节"无最大长度但鼓励简洁"；未设硬性正文上限 | ✅ 正文 4,886 词，简洁 |
| 摘要 | **≤250 词，结构化**（Background / Findings / Conclusions）；最少化缩写、摘要不引参考文献；关键词 3–10 个 | ✅ 已备 `GigaScience_structured_abstract.md`：正文**恰好 250 词**，3 段结构化，9 个关键词，无参考文献 |
| 图规格 | 最终 PDF 宽度 85 mm（半栏）/170 mm（通栏）、最大高 225 mm（含图注）；约 300 dpi；文字 ≥7 pt；线宽 0.25–1 pt；单图 ≤10 MB；**强制提供 alt text**；矢量优先 PDF | ✅ 全部 PDF+PNG、体积 <0.5 MB；⚠️ 排版时按 85/170 mm 复核字号与线宽，并为 6 张图补 alt text |
| 数据可用性 | **强制**：须公开支撑结论的数据与代码（GigaDB 或可信公共库），含仓库名与永久标识符/DOI；须设 `Data availability` 与 `Availability of source code and requirements`；代码须 **OSI 批准 licence**；建议在 workflowhub.eu 注册工作流 | ✅ 数据全为 GEO 开放获取；代码已在 https://github.com/yaoxll/inferred-gold-bias-spatial-omics 以 **MIT licence** 公开发布（commit `9a44483240e3acd51d8a2a2140eae1d912a8d8a0`）；⚠️ 转投 GigaScience 时补 GigaDB/Software Heritage 快照与 DOI 及 `Availability of source code and requirements` 节 |
| 伦理 | 涉及人类受试者须声明知情同意与批准年份；公共去标识数据声明无需伦理审批 | ✅ `Ethics approval and consent to participate` 已声明次级分析、无需审批 |
| 表格 | 表格不得嵌入为图片，须用文字处理软件的表格对象；表题 ≤15 词、表注 ≤300 词 | ✅ 正文无表；附表以 xlsx 独立提交 |
| 费用 | 2025 年 APC：BIB US$3,885；GigaScience US$2,638（DOAJ 上限，以投稿时官网为准） | ⚠️ 投稿前确认经费或减免政策 |

## 三、投稿前人工动作清单（1/3 已完成）

1. ✅ **创建公开代码仓库并推送**：已通过浏览器登录态建仓并用短期 `public_repo` 令牌推送整仓（58 文件，含 MIT `LICENSE`、全部代码/矩阵/图件/Supplementary），令牌已随即撤销；`Manuscript.md` 与投稿系统的 Data availability 已回填真实链接 https://github.com/yaoxll/inferred-gold-bias-spatial-omics 与 commit `9a44483240e3acd51d8a2a2140eae1d912a8d8a0`。
2. **补齐作者信息**：作者姓名、单位、通讯邮箱、ORCID、CRediT 贡献映射与基金信息（Manuscript 中已留明确占位）。
3. **GigaScience 转投时**：将主摘要替换为 `GigaScience_structured_abstract.md`（250 词），补充 `Availability of source code and requirements`，为 6 张主图写 alt text，并按 85/170 mm 复核最终尺寸。
