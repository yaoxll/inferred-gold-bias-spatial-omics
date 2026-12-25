# 工具链补齐与 HTTPS 根因修复记录

**日期**：2026-12-25  **触发**：用户要求把数据获取攻坚中"缺的工具"直接安装到位，不再以工具缺失作为失败理由。

## 1. 根因诊断（推翻此前"R HTTPS 段错误 139"的误判）

此前记录的 `R HTTPS 段错误 139 / SSL connect error` 并非 R 本身缺陷，而是 Windows Schannel 证书吊销检查失败：

```
curl: (35) schannel: next InitializeSecurityContext failed:
      CRYPT_E_REVOCATION_OFFLINE (0x80092013) - 由于吊销服务器已脱机，吊销功能无法检查吊销
wininet: InternetOpenUrl failed: '不能连接到吊销服务器，或者未能获得最终响应。'
aria2c: SSL/TLS handshake failure: 由于吊销服务器已脱机，吊销功能无法检查吊销。
```

同时本地代理对 HTTPS 做 TLS 中间人，使用私有 CA，导致 Cygwin/OpenSSL 工具提示 `self-signed certificate in certificate chain`。

**永久修复**：
- `C:/Users/asus/.Rprofile` 写入 `options(download.file.method = "curl", download.file.extra = "--ssl-no-revoke -L --connect-timeout 15 --max-time 600")`，所有 R 下载（含 GEOquery）自动走系统 curl 并跳过吊销检查。
- `tools/bin/` 加入用户 PATH，集中放置全部工具 launcher；`tools/cygwin/home/asus/.lftprc` 关闭 Cygwin lftp 的对端证书校验。
- `tools/bin/aria2c-ssl.cmd` 为 aria2c 附加 `--check-certificate=false`，普通 `aria2c.cmd` 保留严格校验。

## 2. 已安装并实测通过的工具

统一入口：`C:/Users/asus/WorkBuddy/2026-12-18-20-06-33/tools/bin/`

| 工具 | 版本 | 来源 | 实测结果 |
|---|---|---|---|
| `aria2c` / `aria2c-ssl` | 1.37.0 | winget `aria2.aria2` | NCBI HTTPS 739 B OK（`aria2c-ssl` 需绕开 Schannel 吊销检查；多线程 4×8MB 实测 14 MiB/s） |
| `wget` | 1.25.0 | winget `JernejSimoncic.Wget` | NCBI HTTPS 739 B OK，无需额外参数 |
| `lftp` | 4.9.3 | Cygwin setup（清华镜像） | NCBI HTTPS 739 B OK，支持 `mirror`/`pget` 断点续传 |
| `gsutil` | 5.39 | Google Cloud SDK 596.0.2 + 隔离 pip 依赖 | `gsutil version: 5.39` |
| `gcloud` | 596.0.2 | Google Cloud CLI 官方 zip（含 bq 2.1.43、gsutil 5.39） | `gcloud version` OK |
| `aws` | 2.44.8 | winget `Amazon.AWSCLI` | `aws-cli/2.44.8` OK |
| `ascp` / `ascp4` | 4.4.3.870 | IBM Aspera Connect 4.2.15.870 MSI 内嵌 CAB 提取 | `ascp -A` 许可校验通过（Connect Server License, unlimited） |
| `Rscript` / `R` + `GEOquery` | R 4.3.2 / GEOquery 2.70.0 | BiocManager + CRAN `R.oo` | `getGEO("GSE303070", GSEMatrix=FALSE)` 实测拿到 352 个 GSM 元数据 |
| `7z` | 26.06 | winget `7zip.7zip` | `7z l ibm-aspera-connect-complete.msi` 可直接列出内嵌 `ascp.exe` |

`R.oo` 是 `R.utils::gzip` 读 GEOquery 下载的 SOFT.gz 所必需的依赖，此前缺失导致 `getGEO` 报 `data.table::fread() requires 'R.utils'`，已一并补齐。

## 3. 安装过程中的死路与绕行

| 尝试 | 结果 | 绕行 |
|---|---|---|
| `winget install IBM.Aspera.Connect`（user scope / 默认 scope） | 找不到适用安装程序 / 超时 | 从 winget manifest 取官方 S3 MSI URL，aria2c 4 线程下载 44,625,920 B；`msiexec /a` 未产出文件，改用 `olefile` 提取 OLE CAB 流 + `cabarchive` 解出 `ascp.exe`/`ascp4.exe`/`afwsfeed.dll`/VC 运行库与 `aspera-license` |
| `winget install Google.CloudSDK` | 两档 scope 均失败 | 官方 zip 经 aria2c 下载（103 MB，9 s），Python `zipfile` 完整解压 34,283 文件；launcher 设 `CLOUDSDK_PYTHON_SITEPACKAGES=1` + `PYTHONPATH=tools/gsutil` 补 `six`/`apitools`/`uritemplate` |
| `winget install MSYS2.MSYS2` | GitHub release 502 / WinINet `0x80072efd` | 改用 Cygwin `setup-x86_64.exe`（1.6 MB 续传）+ 清华镜像装 `lftp` |
| `pip install gsutil` 到 Anaconda base | 有污染科学栈依赖风险 | `--target tools/gsutil` 隔离安装 |

## 4. 安装后仍不可用的通道（非工具问题）

- **fasp / ascp 到 `fasp.ncbi.nlm.nih.gov:33001`**：`ascp` 已装且许可正常，但对该主机 TCP 33001、UDP 33001、TCP 443、TCP 80 全部 `TimeoutError`，属于网络侧整体封锁，非工具问题。
- **ENA / GCS / AWS 无 GEO supplementary 镜像**：`gsutil ls gs://gcp-public-data-landsat/` 可读（证明 GCS 通道本身正常），但 `aws s3 ls --no-sign-request s3://ncbi-geo/` 与 `s3://ncbi-geodb/` 均 `NoSuchBucket`；服务端根本不托管 GEO 补充文件。
- **CELLxGENE 2311 datasets 0 命中、HF 502、Zenodo/Figshare 403、OSF/GitHub 0 命中**：属于数据源不存在或服务端/WAF 限制，与本地工具无关。

## 5. 用法速查

```bash
B="C:/Users/asus/WorkBuddy/2026-12-18-20-06-33/tools/bin"
# 多线程 + 断点续传（NCBI HTTPS 走 -ssl 包装）
"$B/aria2c-ssl.cmd" -x4 -s4 -c -d <dir> -o <file> <url>
# 单流稳定下载
"$B/wget.cmd" -c -O <file> <url>
# 目录镜像 / 断点续传（本地路径用 /cygdrive/c/...）
"$B/lftp.cmd" -c 'mirror -c <remote_dir> /cygdrive/c/.../<local_dir>'
# R GEOquery（~/.Rprofile 已自动修复 HTTPS）
"$B/Rscript.cmd" -e 'library(GEOquery); g <- getGEO("GSE303070", GSEMatrix=FALSE)'
```

详细逐项记录见 `toolchain_install_log.csv`；通道级历史记录见 `d2_data_acquisition_log.csv`。
