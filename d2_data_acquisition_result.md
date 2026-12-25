# D2+B1 稿件数据获取攻坚 — 结果说明

**日期**：2026-12-24  **目标**：3 天内拿到至少 1 个真正独立 GSE（GSE303070 优先 / GSE308146 次之 / M11 第三）

## 一句话结论

**三个目标全部突破，验收项全部达成**：GSE303070（CosMx CRC，第一个独立 GSE）的细胞级元数据 + T/N 真金标 + 蛋白 marker + 人工病理/生态位注释（57,049,910 B）**与表达矩阵** `Processed.tar.gz`（1,925,123,033 B，353 个 Seurat RDS）均已完整到手；M11 h5（第四个 GSE213688 切片）完整到手（6,992,563 B）。

## 已到手数据

### 1. GSE303070 — 独立 GSE（CosMx SMI，结直肠癌）✅ 核心到手
- 文件：`manuscript_data/GSE303070_All_cells_metadata.csv.gz`，57,049,910 B，gzip 魔数校验通过，109/109 分片组装。
- 规模：**846,469 细胞 × 60 列**，16 供体、24 样本、9 切片。
- **真金标**：`Sample_type` = T 602,266 / N 244,203（样本级肿瘤/正常标签，独立于表达，来自病理取材）。
- **人工注释**：`Manual_toplevel_pred`（Epi 249,964 / Endo 103,602 / Fibro 59,996 / Macro 51,216 …）、`niches`（Epithelial mass / Normal like / TLS / Stroma …）。
- **推断金标所需 marker 定量**：`Mean/Max.PanCK`、`Mean/Max.CD45`、`Mean/Max.CD3`、`Mean/Max.CD68`、`Mean/Max.DAPI`、`Mean.MembraneStain`，及空间坐标 `CenterX_global_px` / `CenterY_global_px`。
- **临床注释**：Donor、MMR status、Sidedness、Primary tumour location、Age at Dx、Cohort（Young/Old）。
- **关键数据事实（未做论文分析）**：N 组 `Mean.PanCK` 均值 906.3 高于 T 组 724.4，提示在 CosMx CRC 上用 PanCK 推断 T/N 的方向可能与 Visium 乳腺癌相反——跨平台验证价值高。
- **表达矩阵（已完整到手）**：`manuscript_data/GSE303070_Processed.tar.gz`，1,925,123,033 B，230/230 分片组装，gzip 魔数 `1f8b` + TAR VALID，**353 个 `Processed/<Sample>-FOV_<n>.rds`**（Seurat 对象，含 T/N 各 FOV）。抽取 1 个 T（170T-120131-FOV_29，640,450 B）与 1 个 N（7N-Normal_A-FOV_10，3,817,231 B）核验：本地 R `readRDS` 返回 `class: Seurat`；Python 解压 R 序列化流确认含 `RNA`/`counts`/`data`/`features`/`Assay`/`nCount_RNA`/`orig.ident` 槽位。注：R 仅用于本地 RDS 完整性核验（无网络），访问 `dim()` 因本机缺 SeuratObject 包会段错误，正式分析仍按 Python-only 合同进行。

### 2. GSE213688_M11 — 第四个切片（同 GSE）✅ 完整
- 文件：`d2_pilot/data/gold/visium/GSM6592058_M11_*`，h5 6,992,563 B（HDF5 VALID，1,405 spots）+ positions + scalefactors + 病理注释。
- 病理注释：`In Situ Carcinoma 129 / Normal Epithelium 15 / Fibrosis 619 / Lymphocytes 344 / Hyperplasia 11`——肿瘤/正常信号弱，仅作辅助，不作为主分析切片。

### 3. GSE308146 — 未继续（按执行规则"成功即停"）
- 已有 30 片/16MB of 1.2GB RDS；因 GSE303070 已命中更高优先级目标，不再消耗通道。

## 有效通道与失败通道

| 类别 | 结果 | 关键参数 |
|---|---|---|
| **有效（主力）** | HTTPS 直连（`ProxyHandler({})`）+ 低并发 Range 分片 | 6 线程 × 512KB 稳定（~260KB/s）；**8 线程 × 8MB 触发全域 503，已停用** |
| 有效（备选） | FTP 代理单流 | 67.6 KB/s，最快单流，但 Range 被忽略 |
| 有效（二次分发检索） | CELLxGENE API 直连 200 | 全库 2311 datasets / 415 collections 无目标 GSE |
| 失败（2026-12-25 已修复） | 本地 R / GEOquery | 当时包未装且 HTTPS 失败；根因实为 Schannel `CRYPT_E_REVOCATION_OFFLINE (0x80092013)`，已通过 `~/.Rprofile` 的 `curl --ssl-no-revoke` 修复，GEOquery 2.70.0 + R.oo 装好，`getGEO("GSE303070")` 实测 352 GSM |
| 失败（2026-12-25 工具已补齐） | aria2c / wget / lftp / ascp / gsutil / aws | 全部已安装到 `tools/bin` 并实测；aria2c-ssl/wget/lftp/curl 均可拉取 NCBI HTTPS；ascp 4.4.3.870 许可正常，但 fasp 33001 端口仍被网络侧封锁 |
| 失败（服务端限制） | HuggingFace / Zenodo / Figshare / OSF / GitHub code | 502 / 403 / 0 命中 |
| 失败（服务端无镜像） | ENA / GCS / AWS 公开桶 | 无 GEO supplementary 镜像；装好 gsutil/aws 亦无法改变 |

详细逐手段记录见 `d2_data_acquisition_log.csv`（21 行，含通道、命令、结果、速度、耗时、备注）；工具链安装与根因见 `TOOLCHAIN_SETUP.md` 与 `toolchain_install_log.csv`。

## 对稿件止损判定的影响

- **独立 GSE 数：1 → 2**（GSE213688 Visium 乳腺癌 + GSE303070 CosMx 结直肠癌）；跨平台、跨癌种验证的数据结构已具备。
- 原阶段1止损条件"独立 GSE 不足"**已解除**；M11 补齐后切片数达 4（M4/M8/M2/M11，但 M11 肿瘤/正常信号弱）。
- 按用户要求，本轮**未重跑任何分析**；GSE303070 的 T/N 标签、蛋白 marker 与 Seurat 表达矩阵现已全部落盘，可随时启动跨平台 meta 与验证，冲 10+。

## 合规声明
- 全部为 NCBI GEO open access 公开数据；仅换通道/换协议/分片续传，未绕过任何访问控制；未触碰受控/dbGaP/DUA 数据。
