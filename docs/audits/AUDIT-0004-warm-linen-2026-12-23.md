# AUDIT-0004：Warm Linen 预设接入与全鼠尾草背景淘汰审查

**被审计范围**：[warm-linen.json](../../tokens/warm-linen.json)、[warm-linen.css](../../examples/warm-linen.css)、[WARM_LINEN.md](../WARM_LINEN.md)、[DESIGN_PARADIGM.md](../DESIGN_PARADIGM.md)、[ash-marble-demo.html](../../examples/ash-marble-demo.html)、[ash-marble-demo.css](../../examples/ash-marble-demo.css)、[ash-marble-demo.js](../../examples/ash-marble-demo.js)、[validate_ash_marble.py](../../scripts/validate_ash_marble.py)、[test_ash_marble_browser.py](../../tests/test_ash_marble_browser.py)

**关联前序审计**：[AUDIT-0001](AUDIT-0001-ash-marble-2026-10-09.md)、[AUDIT-0002](AUDIT-0002-modern-web-guidance-2026-11-13.md)、[AUDIT-0003](AUDIT-0003-chart-palette-alignment-2026-11-15.md)

**审计与实施日期**：2026-12-23

## 1. 结论与边界

**PASS：完成 `v1.2.0` Warm Linen 推荐默认预设落地、原 `#c3ccb6` 全鼠尾草背景淘汰标记，以及浅/深双主题全量对比度与图表色板校准，同时保持 `v1.0.0` `tokens/design-tokens.json` 除 `version` 字段外零改动。**

- 所有 JSON 权威值均为 sRGB `hex`/`rgba`，无裸 `oklch()`；`examples/warm-linen.css` 遵循 `@layer`、`prefers-contrast: more`、`@supports not (scrollbar-color: auto)` 与无 JS `prefers-color-scheme` 兜底。
- 不代表真实字体文件加载、Firefox/WebKit、读屏软件或全组件 WCAG 认证。

## 2. 发现与修正闭环

| 编号 | 原问题 / 风险 | 修正方案 | 验证门禁 |
|---|---|---|---|
| W-4.1 | 原 `v1.0.0` 豆沙绿画布 `#c3ccb6` 亮度偏暗（`Y=0.582`），`focus #2a78d6` 仅 `2.66:1`、`good-text #006300` 在 `surface-2` 仅 `4.07:1`、`warning #fab219` 作文字仅 `1.10:1` | 新增 `warm-linen`（`#efede7` / `#f7f6f2` / `#e6e4dc`）作为 `v1.2.0` 推荐默认，旧豆沙绿标为 legacy 并保留兼容 | `validate_ash_marble.py` 校验 `v1.0.0` 基线未变，且 `warm-linen` 全文本色对三底色均 `≥ 4.5:1` |
| W-4.2 | `hermes-webui` 中 `destructive #c43232` 在 `surface-2 #e6e4dc` 上仅 `4.29:1`（微低于小字 `4.5:1`） | 保留 `#c43232` 作图形/边框 token `critical`（`4.29–5.04:1 ≥ 3:1`），另设 `critical-text: #b22929`（`5.09–5.99:1 ≥ 4.5:1`） | 校验 `critical-text` 对 `page`/`surface-1`/`surface-2` 全 `≥ 4.5:1` |
| W-4.3 | 原 Sage `v1.0` 分类色直接套暖纸时 `s2`（`2.96/2.51`）、`s4`（`2.00/1.70`）、`s5`（`2.49/2.11`）及 `v396 other #8e9088`（`2.99/2.54`）均未过非文本 `3:1` | 重建独立于鼠尾草 UI 绿与状态绿的暖纸大地/矿物数据色（`s1..s5/other` 全 `≥ 3.91:1`），并重建单调 8 档 `seq` / `heat` 与对比期柱状图色槽 | 校验双主题全部 6 个分类槽对 `surface-1` 与 `surface-2` 均 `≥ 3.0:1`，且色阶零档等于 `surface-2`、亮度严格递减 |
| W-4.4 | 深色 `ink-3 #898781` 在 `#262624` 仅 `4.22:1`、`scrollbar-thumb`（`oklch(0.50 0 0)` ≈ `#636363`）在 `#1a1a19` / `#262624` 上仅 `2.90 / 2.52:1`、原深色 `other #5d5c57` 仅 `2.60 / 2.26:1`、`seq[5] #2a78d6` 对 `seq[1] #0d366b` 仅 `2.71:1` | 深色分别微提亮至 `ink-3: #93918b`（`4.81–6.17:1`）、`scrollbar-thumb: #767672`（`3.32–4.26:1`）、`other: #7a7a76`（`3.52–4.04:1`）及 `seq[5]: #3987e5`（对 `seq[1]` `3.28:1`，对齐 `s1`）；高对比模式下 `prefers-contrast: more` 切至黑白 | 校验深色文字、滚动条、状态文字、`seq[5]` meter 对比度与全部数据色门限 |
| W-4.5 | 源码中裸 `oklch()` 不兼容旧工具链，且全局强设 `scrollbar-width: thin` 会缩小拖拽目标 | `warm-linen.json` 与 `warm-linen.css` 统一使用 `hex`/`rgba`（仅文档元数据列 `oklchReference`）；保持 `scrollbar-width: auto`，并以 `@supports not (scrollbar-color: auto)` 隔离 WebKit 回退 | 静态检查 `warm-linen.css` 无裸 `oklch(`、无 `scrollbar-width: thin`、无 `color-mix(in oklch` |

## 3. 验证记录

```bash
python3 scripts/validate_ash_marble.py .
node --check examples/ash-marble-demo.js
ASH_MARBLE_CHROMIUM=/usr/bin/google-chrome ASH_MARBLE_ARTIFACT_DIR=/tmp/warm-linen-verify python3 tests/test_ash_marble_browser.py
git diff --check
```

- `validate_ash_marble.py`：
  - `v1.0.0` `tokens/design-tokens.json` 基线除 `version` 外零改动；
  - `warm-linen` 浅色最低文本对比度 `4.661:1`、最低柱/轨道对比度 `3.912:1`；
  - `warm-linen` 深色最低文本对比度 `4.811:1`、最低柱/轨道对比度 `3.518:1`；
  - `ash-marble` `pale` / `gray` 全部既有门限保持通过（`4.508:1 / 3.062:1` 与 `4.845:1 / 3.398:1`）；
  - 107 处 Markdown 链接/锚点、代码围栏、HTML/ARIA ID、本地资产、`warm-linen.css` 无裸 `oklch()` / 无 `color-mix(in oklch` / 无 `scrollbar-width: thin` 与全部 15 节基线章节通过。
- `test_ash_marble_browser.py`（Chromium `156.0.8078.79`）：6/6 用例通过（6.484s），覆盖 **36 种主题状态 × 5 种视口宽度 = 180 个布局检查点**，含无脚本浅/深系统跟随（默认 `warm-linen` `#efede7` / `#0d0d0d`）、150% `rem` 缩放、200% 整页与纯文本放大、粗指针 `44px` 触控目标、跨标签 `storage` 同步、`focusgroup` 与滚动驱动遮罩回退路径，以及视觉抽检 `1440px` / `320px` 浅色与深色截图。
