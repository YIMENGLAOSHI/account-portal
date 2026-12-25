# account-portal — 项目矩阵站点

YIMENGLAOSHI 账号的公开项目矩阵站点（静态、零依赖、无第三方 CDN/字体）。
Pages 地址：https://YIMENGLAOSHI.github.io/account-portal/

## 为什么存在

账号有 135 个仓库，但缺一处**面向外部读者的统一入口**：各仓 README 面向使用者，
账户门户仓（原 `yimeng2026`，2026-12-25 已随账号改名重命名为 `YIMENGLAOSHI`）
面向索引，两者都不是网页。本站补这一层，并且把**证据强度分级**
（L1 实测 / L2 机器可复核 / L3 文献锚定 / L4 机理仿真 / L5 未核实）写进每个页面——
这是本站与普通"作品集"最大的区别：宁可少说，不可越级声称。

## 组成

| 文件 | 内容 | 数字来源 |
|---|---|---|
| `site/index.html` | 门户、集群卡片、分级口径 | 统计块由脚本注入，非手写 |
| `site/vehicle-ir.html` | 载具内核、时龄修复、铁路与塔吊闭环 | 仓内工件与 CI |
| `site/bioir.html` | BioIR 契约与跨物种迁移骨架 | `conformance`、`results/latest.json` |
| `site/music.html` | 乐谱 IR 与《退潮》改稿量化 | 交付目录实测 JSON |
| `site/garden.html` | 24 条研究线与模拟器 | 自检输出、台账 CSV |
| `site/audit.html` | heng / evidence-schema / seam-audit / 无头切片 | ledger 链、产物计数、GitHub API |
| `site/sylva.html` | TOE-SYLVA / PFE 与跨平台确定性治理 | 各仓 README 自述字段 |
| `site/repos.html` | 全量仓库索引（可搜索） | `data/repos.json` |

## 复现

```bash
python fetch_repos.py    # 抓 GitHub API 快照 → data/repos.json（需本机已配置 github.com 凭据）
python build_site.py     # 生成 repos.html 并注入首页统计块
```

`index.html` 等内容页是手写源文件，构建脚本只在两处标记之间替换统计，不重写正文：

```html
<!--STATS:BEGIN--> … <!--STATS:END-->
<!--SNAP:BEGIN--> … <!--SNAP:END-->
```

## 纪律

- 页面上的统计数字一律程序生成；手写数字必须能在被引用的仓里指到具体工件/字段。
- 外部转述的信息只进 L5，并显式标注"未核实"。
- 不声称功能安全、不声称已在真实车辆/线路/临床验证。
- 不放本机路径（临时调试路径除外，已在成稿中清除）、不含凭据与内部台账内容。

## 发布

两条独立通路，任一挂了另一条仍在：

1. **GitHub Pages**：`main` 分支的 `site/` 目录（见 `.github/workflows/pages.yml`）
2. **QW Pages**：由桌面受控发布流程发布同一 `site/` 目录

## 账号改名（`yimeng2026` → `YIMENGLAOSHI`）的善后

改名后 GitHub **不重定向用户名**，因此以下三类引用会静默失效。2026-12-25 逐项取证并修复：

| 症状 | 取证 | 处理 |
|---|---|---|
| 14 个归档仓 README 里 `github.com/yimeng2026/...` 死链 | 逐仓拉 README 正则统计（代码搜索**不索引归档仓**，返回 0 是假阴性） | 解档→仅替换链接域名→重新归档，共 64 处，复验残留 0 |
| 主页 README 不再渲染 | 抓 `github.com/YIMENGLAOSHI` 页面，无门户标题、无 `yimeng2026` 字样 | 门户仓重命名为 `YIMENGLAOSHI`（GitHub 保留旧仓 URL 跳转） |
| 用户站点 404 | `https://yimeng2026.github.io/` → 404，且新名下无占位仓 | 重命名为 `YIMENGLAOSHI.github.io` → `https://yimenglaoshi.github.io/` 恢复 200 |
