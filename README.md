# Sage Design Paradigm

面向数据密集型工具的通用设计范式：**柔光暖纸画布、≤10% 鼠尾草角色色、数字优先、紧凑布局、中性控件、诚实的数据表达**。

从 `cc-usage-viewer` 与 `disk-usage` 的设计文档中提取共同语言，去除业务绑定，并将差异保留为可选模式；`1.2.0` 起依据 `hermes-webui` 实测演进新增 **Warm Linen** 作为推荐默认浅色预设，**淘汰原全画布豆沙绿（`#c3ccb6`）背景**（仅保留在 `v1.0.0` 基线中作历史兼容）。适用于统计看板、资源分析、运维工具、用量报告与只读快照浏览器；不是面向所有产品类型的万能 UI 规范。

## 文档入口

| 文件 | 用途 |
|---|---|
| [DESIGN_PARADIGM.md](docs/DESIGN_PARADIGM.md) | 核心规范、组件、交互、数据契约、响应式与验收要求 |
| [design-tokens.json](tokens/design-tokens.json) | 框架无关的 `1.0.0` 历史基线、排版、几何与动效默认值 |
| [Warm Linen 推荐预设](docs/WARM_LINEN.md) | `1.2.0` 推荐默认：柔光暖纸、≤10% 鼠尾草角色色、AA 状态文字与暖纸图表色板 |
| [warm-linen.json](tokens/warm-linen.json) | Warm Linen 浅／深／可选 OLED 及圆角、浮层材质 Token overlay |
| [Warm Linen CSS 示例](examples/warm-linen.css) | 可移植 CSS recipe（`hex`/`rgba` 基线、高对比滚动条、无侧条引用与状态徽标） |
| [Ash Marble 可选主题](docs/ASH_MARBLE.md) | 苍白／苍灰配色、石纹适用范围、矿物蓝 KPI 强调 |
| [ash-marble.json](tokens/ash-marble.json) | 可选配色及材质 Token overlay |
| [Ash Marble CSS 示例](examples/ash-marble.css) | 接入项目时可移植的 CSS recipe 与纹理素材 |
| [燕麦暖石与石墨暖灰](docs/MID_TONES.md) | 源自 Hermes WebUI 的中明度浅色与深色预设 |
| [mid-tones.json](tokens/mid-tones.json) | 中明度主题的界面、状态、阅读与图表 token |
| [中明度 CSS 示例](examples/mid-tones.css) | 可移植的主题层与浏览器颜色方案设置 |
| [离线主题预览](examples/ash-marble-demo.html) | 五套配色切换、固定演示数据及精确值表格 |
| [Ash Marble 审查记录](docs/audits/AUDIT-0001-ash-marble-2026-10-09.md) | 对照全部 15 节范式的发现、修正、验证证据与未测边界 |
| [现代 Web 平台升级记录](docs/audits/AUDIT-0002-modern-web-guidance-2026-11-13.md) | 对照 `modern-web-guidance` 完成的排版缩放、暗色降级、工具栏、容器查询与验证 |
| [图表与柱状条配色审查记录](docs/audits/AUDIT-0003-chart-palette-alignment-2026-11-15.md) | 苍白／苍灰双色调下柱状图、分类横条与连续色阶的对比度与色调对齐 |
| [Warm Linen 审查记录](docs/audits/AUDIT-0004-warm-linen-2026-12-23.md) | 全鼠尾草背景淘汰、Warm Linen 对比度与图表色板校准验证 |
| [ADOPTION_TEMPLATE.md](docs/ADOPTION_TEMPLATE.md) | 接入新项目时填写的业务与实现契约 |
| [EXTRACTION_NOTES.md](docs/EXTRACTION_NOTES.md) | 来源、提取方法、差异取舍与验证边界 |

## 使用方法

1. 阅读通用范式，先确定信息层级与数据口径，再选择组件。
2. 将适配模板复制到目标项目，填写指标、分母、筛选范围、刷新方式、状态持久化及验收矩阵。
3. 将 JSON token 映射为 CSS 变量或所用框架的主题配置；它是普通 JSON，**不是 DTCG 格式或可直接运行的组件库**。
4. 在目标项目实现组件和交互，并完成实际浏览器、键盘及主题验证。
5. 将目标项目的例外写入本地设计文档，不用业务规则反向污染通用核心。

### 给 Agent 的使用提示

```text
遵循 docs/DESIGN_PARADIGM.md、docs/WARM_LINEN.md 与 tokens/warm-linen.json 的 Sage（Warm Linen）设计语言（原全画布豆沙绿 #c3ccb6 已淘汰）。
先填写 docs/ADOPTION_TEMPLATE.md 所列的数据和交互契约。
保留数字优先、中性控件、双主题、四边细边框（禁用侧边高亮竖条）和清晰统计口径。
按业务选择可选组件，不照搬来源项目的卡片数量、分页大小、指标公式或路径。
明确区分规范要求、已实现行为和未验证能力；不得把本仓库当成已完成的 UI 实现。
```

## 主题选择

**新项目默认推荐 [Warm Linen](docs/WARM_LINEN.md)**：采用柔光暖纸画布（`#efede7`）、去纯白暖ivory卡片（`#f7f6f2`）、沉底暖石（`#e6e4dc`）与 ≤10% 鼠尾草绿角色色（`#2d583e` / `#336447`），同时补齐 AA 达标的状态文字色、高对比滚动条与重新校准的暖纸图表色板。原 `1.0.0` 全画布豆沙绿（`#c3ccb6`）已淘汰，仅保留在 `tokens/design-tokens.json` 中供存量项目兼容。

若项目需要更冷、更苍白的灰白界面，仍可按 [Ash Marble](docs/ASH_MARBLE.md) 使用 `pale`（苍白）或 `gray`（苍灰）浅色调；大卡片可按需叠加低对比大理石纹理，按钮和输入框始终无纹理。单个主要 KPI 可用对应主题的强调色强化层级，不能把强调色当作成功／异常状态。字体仍以 Space Grotesk + Noto Sans SC 为准，仓库不分发字体文件。

偏好中明度时，可选 **Oat Stone（燕麦暖石）** 的 `#bdb6ab` 暖石浅色画布，或 **Warm Graphite（石墨暖灰）** 的 `#4c4a46` 石墨深色画布。两套预设各自固定浅色或深色，都有独立校准的看板图表色板。接入方法与实测边界见[中明度预设](docs/MID_TONES.md)。

[离线示例](examples/ash-marble-demo.html) 默认使用 Warm Linen，展示五套配色、标准主题的自动/浅色/深色模式、两种 Ash 浅色调和纹理切换。图表附精确值表格与模拟数据口径，字体使用本机 fallback。标准主题的验证方法见 [Warm Linen 规范](docs/WARM_LINEN.md#6-验证与边界)与 [Ash Marble 规范](docs/ASH_MARBLE.md#7-验证与接入验收)。

## 范围

本仓库交付**规范、配置参考与独立演示源码**，不包含生产应用、通用组件库、字体二进制、实时数据、原始快照或来源项目的完整文档副本。没有新增前端框架、图表库或构建依赖；字体接入时由项目自行检查许可并本地托管。静态验证仅需 Python 标准库；可选无头浏览器测试需要开发环境已有的 Python Playwright 与 Chromium，不属于应用运行依赖。

`1.3.0` 新增燕麦暖石和石墨暖灰。提取基线及内容指纹见[来源说明](docs/EXTRACTION_NOTES.md)。
