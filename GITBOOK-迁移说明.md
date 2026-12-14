# GitBook 迁移说明

本文件说明把 `ai-eval` 章节稿整理为 GitBook 内容版本的组织方案、审计发现与校验结果。原稿保留在工作区根目录，未作修改；可直接发布的文件集位于 `gitbook/`。

## 1. 交付物与文件组织

| 路径 | 作用 |
|---|---|
| `gitbook/book.json` | GitBook 站点配置：标题、语言、目录入口、插件 |
| `gitbook/SUMMARY.md` | 目录与导航顺序，分四个部分，附录与研究资料单列 |
| `gitbook/README.md` | 书籍首页：定位、章节结构、阅读路径、写作约定、已知局限 |
| `gitbook/part1-orientation/` | 第 1–2 章：岗位画像、被测对象 |
| `gitbook/part2-methods/` | 第 3–6 章：评分器、基准有效性、公开基准、统计设计 |
| `gitbook/part3-engineering/` | 第 7–10 章：评测集、平台、安全、工具链 |
| `gitbook/part4-cases/` | 第 11 章与附录 A/B/C |
| `gitbook/research/` | JD 语料库、统计脚本及说明页 |
| `gitbook/assets/` | 图片目录（当前无图片，保留 `.gitkeep`） |
| `build_gitbook.py` | 转换脚本，可从原稿重新生成 `gitbook/` |
| `verify_gitbook.py` | 校验脚本，检查链接、锚点、代码块标记 |

分目录采用 ASCII 名称以避免 URL 编码差异；文件名保留原稿中文名，便于与既有引用对照。章节编号不重排，避免破坏正文中的"第 X 章 / 第 X.Y 节"引用体系。

## 2. 导航顺序

按"岗位与对象 → 方法 → 工程 → 案例与附录"的顺序组织，章内编号保持 1→11 递增：

1. **第一部分 定位与被测对象**：第 1、2 章。先回答"招什么岗、评什么对象"。
2. **第二部分 评测方法**：第 3、4、5、6 章。评分器 → 基准有效性 → 公开基准 → 统计设计。
3. **第三部分 评测工程**：第 7、8、9、10 章。评测集 → 平台 → 安全专题 → 工具链。
4. **第四部分 案例与附录**：第 11 章，附录 A、B、C。
5. **研究资料**：语料库与复算脚本，作为独立入口，不混入正文。

首页的"阅读路径"保留原稿的四条路线，并改为可点击链接，覆盖 Harness/Agent 评测、平台工程、算法研究、内部体系建设四类读者。

## 3. 统一规范

- **标题层级**：每页一个 H1（章标题）；章节小节用 H2（`X.Y`），子节用 H3（`X.Y.Z`）；章末 `## 来源`；附录用 `## X.Y`。层级与原稿一致，未升降级。
- **本章结论**：11 章统一为 `> **本章结论**` 的加粗块引用。
- **内部链接**：所有"第 X 章"转为章级链接，"第 X.Y 节"转为带锚点的小节链接，"附录 X.Y"转为附录锚点，`research/...` 转为资料页链接。共转换章级链接 210 处、小节链接 99 处、附录链接 16 处、资料链接 11 处。
- **图片路径**：统一存放在 `gitbook/assets/<章节号>-<主题>/<文件名>.png`，正文用 `![说明](../assets/<章节号>-<主题>/<文件名>.png)` 引用。当前正文无图片，目录已预留。
- **代码块**：4 个无语言标记的公式块补为 `text`，YAML 评分器示例保留 `yaml`，共 8 个代码块均有语言标记。
- **正文格式**：保留原稿的表格、列表、加粗与引号风格；未做口语化改写或比方式解释。

## 4. 审计发现与处理

**重复与交叉内容（有意保留，改为可跳转）**

| 内容 | 出现位置 | 处理 |
|---|---|---|
| METR 补丁研究（296 个补丁、24.2 个百分点） | 第 4.7 节、第 11.6 节 | 前者为有效性论证，后者为案例；保留两处并互链 |
| Intercom 解决率口径 | 第 6.6 节、第 11.7 节 | 第 11.7 节原有文字回指改为链接 |
| Terminal-Bench 构建流程与审查人时 | 第 4.4 节、第 7.6 节 | 保留，第 7.6 节回指第 4 章 |
| "两个 harness"的区分 | 第 2.1 节、第 10.1 节 | 第 10.1 节回指第 2 章，避免术语重复定义 |
| 模型升级后的再基线 | 第 2.6 节、第 8.4 节 | 第 8.4 节回指第 2 章 |

**缺失与结构问题**

1. 原稿 14 个文件平铺在根目录，无分组导航 → 建立四部分 SUMMARY 结构。
2. 所有交叉引用为纯文本，读者需手动翻章 → 已全部转为站内链接。
3. 研究资料仅以代码路径出现，GitBook 中不可点击 → 新增资料页与可下载脚本链接。
4. 无图片资源约定 → 建立 `assets/` 目录与命名规则。
5. 原 README 的"状态"列全部为"已完成"，无信息量 → 首页表格删除该列；"章"列改为链接。
6. 原稿明确未覆盖多模态评测、训练阶段评测、合规要求与部署展示（附录 C.6）→ 不补写，在首页"已知的局限"中链接到该节。
7. 正文数字核实状态沿用 2026-12-12 → 在首页与附录 C 保持一致的日期声明。

内容层面未发现需要删除的重复段落，也未发现章节编号冲突、术语定义矛盾或来源标注缺失。

## 5. 校验结果

运行 `python verify_gitbook.py` 的输出：

```
Markdown 文件数: 18
错误: 0
警告: 0
```

校验覆盖：SUMMARY 与正文全部相对链接的目标文件存在；带锚点的链接对应标题 slug 存在；正文无遗留的纯文本交叉引用；所有代码块带语言标记。

## 6. 发布步骤

1. 将 `gitbook/` 目录内容作为站点根目录（不要包含外层的 `build_gitbook.py`、`verify_gitbook.py` 与原稿）。
2. 安装 GitBook CLI 后在目录内执行 `gitbook install` 安装 `book.json` 中声明的插件，再执行 `gitbook build` 生成 `_book/`。
3. 把 `_book/` 部署到任意静态托管服务。若后续新增图片，按第 3 节的 `assets/` 命名规则存放后再构建。
4. 原稿若有更新，先修改工作区根目录的章节文件，再运行 `python build_gitbook.py` 重新生成，最后运行校验脚本。

## 7. 目录配置文件内容

`book.json`：

```json
{
  "title": "大模型、Agent 与 Harness 评测：面向岗位的知识体系",
  "description": "面向大模型 / Agent / Harness 评测工程师的知识体系：岗位画像、被测对象、评分器、基准有效性、统计设计、评测集与平台工程、安全评测、工具链与落地案例。",
  "author": "zing",
  "language": "zh-CN",
  "root": ".",
  "structure": {
    "readme": "README.md",
    "summary": "SUMMARY.md"
  },
  "plugins": []
}
```

发布说明（2026-12-13 实测）：
- GitBook CLI 3.2.3 与 Node.js 22 不兼容，构建时使用 Node 12（`NODE_OPTIONS= npx -y node@12.22.12 "$(npm root -g)/gitbook-cli/bin/gitbook.js" build`），并清除运行时注入的 `NODE_OPTIONS` shim。
- 修复了 `cpr@1.1.1` 的 `confirm()` 在 Windows 上把瞬时 `ENOENT` 当作致命错误的问题（忽略 `ENOENT`），否则资源复制阶段会中断。
- `anchors` 等第三方插件依赖的 `cheerio` 当前版本需要 `node:stream`（Node 14+），与 Node 12 不兼容，故发布版只用内置插件（含 `search` 与 `lunr` 搜索）。小节锚点由 GitBook 标题自动生成，不依赖 `anchors` 插件。
- 构建产物在 `gitbook/_book/`，已推送到 GitHub 仓库 `zingzheng/ai-eval-docs` 的 `gh-pages` 分支（commit `18e0e12`）。
- GitHub Pages 已在仓库设置中启用（Source = `gh-pages` / root）。2026-12-13 实测：站点地址 `https://zingzheng.github.io/ai-eval-docs/` 返回 200，全部 16 个 HTML 页面逐一在线校验均为 200。
- 注意：GitHub Pages 的 REST API（`GET /repos/{owner}/{repo}/pages`）此时仍返回 404，与站点实际可访问的状态不一致。这是 API 视图与 CDN 部署状态的差异，不影响访问；判断站点是否上线应以实际 HTTP 请求为准。

`SUMMARY.md`：

```markdown
# 目录

- [本书说明](README.md)

- 第一部分 定位与被测对象
  - [第 1 章 岗位画像：大厂在招什么样的评测工程师](part1-orientation/01-岗位画像.md)
  - [第 2 章 被测对象：模型、Agent 与 Harness](part1-orientation/02-被测对象-模型Agent与Harness.md)

- 第二部分 评测方法
  - [第 3 章 评测的形式化与评分器工程](part2-methods/03-评测形式化与评分器工程.md)
  - [第 4 章 基准的有效性：任务、判定与数据](part2-methods/04-基准有效性.md)
  - [第 5 章 公开基准地图：选型与读法](part2-methods/05-公开基准地图.md)
  - [第 6 章 统计与实验设计：让结论可复现、可比较](part2-methods/06-统计与实验设计.md)

- 第三部分 评测工程
  - [第 7 章 评测集工程：来源、分层、版本与归因](part3-engineering/07-评测集工程.md)
  - [第 8 章 持续评测与平台工程：让评测接入研发流程](part3-engineering/08-持续评测与平台工程.md)
  - [第 9 章 安全与越权评测](part3-engineering/09-安全与越权评测.md)
  - [第 10 章 开源框架与工具链](part3-engineering/10-开源框架与工具链.md)

- 第四部分 案例与附录
  - [第 11 章 落地案例拆解](part4-cases/11-落地案例拆解.md)
  - [附录 A JD 索引](part4-cases/附录A-JD索引.md)
  - [附录 B 术语表](part4-cases/附录B-术语表.md)
  - [附录 C 参考来源与核实状态](part4-cases/附录C-参考来源与核实状态.md)

- 研究资料
  - [研究资料与复算脚本](research/README.md)
```

## 8. 切换到 GitHub Actions 发布（2026-12-14）

源文件分支与发布流程分离：仓库默认分支 `main` 只保存根目录原稿、`research/`、`gitbook/{book.json,SUMMARY.md,README.md,research/README.md,assets/.gitkeep}`、构建脚本与 `.github/workflows/pages.yml`。`gitbook/part*/*.md`、`gitbook/research/jd-corpus.md`、`gitbook/research/jd_tally.py`、`gitbook/_book/`、`gitbook/node_modules/` 均为生成物，由 `.gitignore` 排除。

发布流程：push 到 `main` 触发 `.github/workflows/pages.yml`；workflow 使用 Python 3 运行原稿转换与校验，使用 Node 12.22.12 全局安装 `gitbook-cli@2.3.2`，依次执行 `scripts/patch_npm_fs.py`（修补 gitbook-cli 内置 npm 5.1.0 的 graceful-fs 在 Node 12 下的 `stat` 兼容问题）、`scripts/install_gitbook.py`（用 npm 6 安装 GitBook 3.2.3 到 `GITBOOK_DIR`）、`scripts/patch_cpr.py` 与 `gitbook build gitbook`，最后通过 `actions/upload-pages-artifact` 与 `actions/deploy-pages` 发布。不使用 `gitbook fetch`：该命令走 CLI 内置 npm 5.1.0，在 Node 12 下会因 `graceful-fs` 兼容问题中断。`gitbook-cli` 必须全局安装：若作为本地 devDependency，其内置 npm 5.1.0 会被提升到项目 `node_modules` 顶层，`gitbook build` 同样会触发该错误。需要在仓库设置中把 Pages 的 Build and deployment → Source 改为 GitHub Actions；切换后原 `gh-pages` 分支仅保留历史，不再参与发布。

版本固定方式：workflow 固定 `gitbook-cli@2.3.2` 与 Node 12.22.12；`scripts/install_gitbook.py` 固定 GitBook 运行时为 3.2.3；`package-lock.json` 不含 npm 依赖，仅保留项目元信息。GitBook 3.2.3 及其依赖属于较早期的工具链，安装时会报告大量弃用与历史漏洞警告；这是固定老版本构建环境的代价，发布物本身是静态 HTML。

本地构建命令：`npm install -g gitbook-cli@2.3.2 && npm run build`。若运行环境注入了 `NODE_OPTIONS`，需要先清空，否则 Node 12 加载 shim 会失败。
