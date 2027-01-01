# Warm Linen · 柔光暖纸与节制鼠尾草角色色（1.2.0 推荐默认）

> **状态**：推荐默认浅色预设，版本 `1.2.0`。**自 `1.2.0` 起，原本的全画布豆沙绿浅色背景（`#c3ccb6`）正式标记为已淘汰（legacy），仅在 `tokens/design-tokens.json` 中保留原值以维持 `1.0.0` 基线兼容与老项目回退；所有新项目默认采用 Warm Linen。**
>
> 基线：[DESIGN_PARADIGM.md](DESIGN_PARADIGM.md)；机器可读 token：[warm-linen.json](../tokens/warm-linen.json)；可移植 CSS recipe：[warm-linen.css](../examples/warm-linen.css)；冷灰可选主题：[ASH_MARBLE.md](ASH_MARBLE.md)；离线示例：[ash-marble-demo.html](../examples/ash-marble-demo.html)；审查记录：[AUDIT-0004](audits/AUDIT-0004-warm-linen-2026-12-23.md)。

## 1. 淘汰全鼠尾草背景的原因与核心原则

原 `1.0.0` 的全画布豆沙绿（`#c3ccb6`，相对亮度 `Y=0.582`）在长时间阅读与大屏高密界面中存在四项现实局限：

1. **画布亮度偏暗、层次受压**：`ink-1` 对比度仅 `8.82:1`，`focus #2a78d6` 对画布仅 `2.66:1`（未达 WCAG 1.4.11 非文本 `3:1`），`good-text #006300` 在 `surface-2` 上仅 `4.07:1`。
2. **缺乏独立的品牌角色色与文字级状态色**：原基线仅提供 `#fab219`（对画布 `1.10:1`），无法直接用于警示文字或浅底徽标。
3. **大面积带色画布疲劳与反光两难**：纯白卡片（`#ffffff`）刺眼，而全幅绿色背景易干扰数据分类色与照片/文档内容。
4. **演进验证**：来源实践（`hermes-webui` `v396–v517`）在否决全幅豆沙绿（`v202`）与偏亮青瓷（`v395` `#eff4f0`/`#fbfcfa`）后，定稿为 **方案 A2 · 柔光暖纸 + ≤10% 鼠尾草角色色**。

**核心原则**：

- **90% 中性暖纸 + ≤10% 鼠尾草角色色**：画布、卡片、凹槽与正文全部采用低彩度亚麻暖灰；鼠尾草绿（`#2d583e` / `#336447` / 淡高亮 `#dfe8e1`）仅用于主按钮、焦点环、单一主 KPI、少量强调面与微边框。
- **去纯白卡片 + 三级表面**：`surface-2 (#e6e4dc) < page (#efede7) < surface-1 (#f7f6f2)`，兼顾层次与长时间阅读舒适度；严禁在 `card` / `popover` 内误用与卡片同色的次级底槽造成坍塌。
- **零侧边高亮竖条（硬红线）**：所有卡片、提示条、引用块与 Callout 禁止使用加粗/彩色 `border-left` 或 `::before` 左侧竖条，统一改用四边 `1px` 细框扁平卡或无框圆点行。
- **强调色、实体色与状态色三维独立**：数据分类色不复用 UI 绿或语义状态绿，变化方向默认中性箭头。

## 2. 核心色板与实算对比度

完整机器可读值见 [warm-linen.json](../tokens/warm-linen.json)（权威值为 `hex`/`rgba`，`oklchReference` 仅作广色域参考）。

### 2.1 浅色（推荐默认）

| Token | 值 | 对 `page` / `surface-1` / `surface-2` 对比度 | 用途 |
|---|---|---|---|
| `page` | `#efede7`（`Y=0.847`） | — | 柔光暖亚麻画布，替代 `#c3ccb6` |
| `surface-1` | `#f7f6f2`（`Y=0.921`） | vs `page` `1.08:1` | 卡片、弹窗、主输入框（去纯白反光） |
| `surface-2` | `#e6e4dc`（`Y=0.775`） | vs `surface-1` `1.18:1` | 沉底槽、轨道、分段底槽、代码块 |
| `accent` | `#e2e0d7` | vs `surface-1` `1.22:1` | 中性 hover / 选中表面（非文字色） |
| `ink-1` | `#1b1f1d` | `14.23 / 15.41 / 13.09` | 主正文与多数数字 |
| `ink-2` | `#363e39` | `9.42 / 10.19 / 8.66` | 次级文字、标签、表头 |
| `ink-3` | `#565e59` | `5.71 / 6.18 / 5.25` | 辅助说明与时间戳 |
| `hairline` | `rgba(24,30,26,0.10)` | 叠 `surface-1` `1.22:1` | 四边 `1px` 细框 |
| `wash` | `rgba(24,30,26,0.05)` | — | 轻量 hover 叠加 |
| `primary` | `#2d583e`（fg `#f7f6f2`） | `6.96 / 7.54 / 6.40`（fg `7.54`） | 主操作色（≤10% 面积） |
| `focus` | `#336447` | `5.87 / 6.36 / 5.40` | 同色系键盘焦点环 |
| `role-tint` | `#dfe8e1`（fg `#142d26`） | fg `11.70:1` | 淡鼠尾草突出块 / 引用面 |
| `scrollbar-thumb` | `#73726b` | `4.13 / 4.47 / 3.79` | 滚动条滑块 |
| `good` / `good-text` | `#166534` | `6.09 / 6.59 / 5.60` | 成功 / 正常状态 |
| `warning` / `warning-text` | `#8a5600` | `5.26 / 5.69 / 4.83` | 警示 / 降级状态 |
| `critical` / `critical-text` | `#c43232` / `#b22929` | 图形 `4.66+` / 文字 `5.53 / 5.99 / 5.09` | 异常图标边框 / 文字小字分离 |
| `running`（可选） | `#4e49a3` | `6.39 / 6.92 / 5.88` | 运行中 / 进行中 |
| `advisory`（可选） | `#0369a1` | `5.07 / 5.49 / 4.66` | 提示性信息（配空心圆环防混淆） |

### 2.2 深色与可选 OLED

深色保留原 Sage 权威近黑画布（`#0d0d0d` / `#1a1a19` / `#262624`），仅注入淡鼠尾草角色色与对比度加固后的滚动条/状态文字 token：

- `primary: #93c69d`（fg `#0d0d0d`，`10.0:1`）、`focus: #7cb48a`（`8.10 / 7.26 / 6.32`）、`role-tint: #2a3932`（fg `#ffffff`，`12.14:1`）、`scrollbar-thumb: #767672`（`4.26 / 3.82 / 3.32`）。
- 状态文字：`good-text: #4ade80`、`warning-text: #fbbf24`、`critical-text: #f87171`、`running: #ada4f9`、`advisory: #38bdf8`。
- 可选 `optionalOled` 纯黑档仅作业务显式 opt-in，**不改变 `auto → light → dark → auto` 标准循环**，`auto` 永不解析为 OLED。

## 3. 暖纸图表色板与连续色阶

原 Sage `v1.0` 的 `s2 #eb6834`（`2.96/2.51`）、`s4 #eda100`（`2.00/1.70`）、`s5 #e87ba4`（`2.49/2.11`）在暖纸底色上均跌破非文本 `3:1`，不能直接复用。Warm Linen 重新校准为独立于鼠尾草 UI 绿的低饱和大地/矿物色系，在 `surface-1` 与 `surface-2` 上全部 `≥ 3.9:1`：

| 槽位 | Light | 对 `surface-1` / `surface-2` | Dark | 对 `surface-1` / `surface-2` |
|---|---|---|---|---|
| `s1`（钢蓝） | `#2f6690` | `5.67 / 4.82` | `#3987e5` | `4.79 / 4.17` |
| `s2`（赤陶） | `#b85028` | `4.61 / 3.91` | `#d95926` | `4.48 / 3.90` |
| `s3`（灰青） | `#1f7268` | `5.30 / 4.50` | `#199e70` | `5.11 / 4.45` |
| `s4`（赭石） | `#946200` | `4.85 / 4.12` | `#c98500` | `5.67 / 4.94` |
| `s5`（梅紫） | `#9b4368` | `5.72 / 4.86` | `#d55181` | `4.41 / 3.84` |
| `other`（暖灰石） | `#6d7068` | `4.66 / 3.96` | `#7a7a76` | `4.04 / 3.52` |

- 对比期柱状图：浅色 `priorPeriod: #d9d6cd` + `1px solid priorBorder #66645c`（对 `surface-1` `5.48:1`、对填充 `4.08:1`）vs `currentPeriod: #2f6690`（对上期填充 `4.22:1`）。
- 8 档顺序色阶（零档对齐 `surface-2`，亮度严格单调递减）：`seq-0..7` 为钢蓝渐变，`heat-0..7` 为灰青鼠尾草渐变，详见 [warm-linen.json](../tokens/warm-linen.json)。

## 4. 圆角、材质、阅读与交互扩展约定

1. **圆角语义分离**：`sm: 4px` / `md: 6px` / `lg: 8px` / `modal: 12px` / `pill: 999px`（严禁把 `--radius-full` 设为 `6px` 混淆真胶囊与矩形按钮）。
2. **可选浮层轻玻璃（严格限域）**：`edgeHighlight`（浅色 `rgba(255,255,255,0.72)`，深色 `0.05`）与 `glassMixPercent`（`78% / 72%`、`toastSurfaceMixPercent: 88%`、`blur(18px)`）**仅准用于**移动端吸顶/吸底 chrome、Popover、Dialog 与短暂 Toast 抽屉；**严禁**用于普通内容卡片。
3. **暖纸阅读强调**：行内代码可选赤陶 `#802913`（`7.35–8.65:1`）或梅紫 `#5b3275`（`7.64–9.00:1`）；高密文档/路径视图只染前景色不画胶囊底，防棋盘格噪点。浮动在白纸外部文档（如 PDF 页）上的浮标改用纸面感知深灰胶囊 `rgba(24,28,25,0.76)` + `#f7f6f2`。
4. **扁平引用与单/多选药丸**：引用块用 `.wl-quote`（四边 `1px hairline` + `surface-2` 55% 混合）；单选视图/桶过滤用实心 `primary`，多选/标签叠加用 `.wl-pill--tinted`（13% 主色浅底 + `1px primary` 描边）。
5. **滚动条与高对比偏好**：设置 `accent-color: var(--primary)` 与 `scrollbar-color`（不将滚动容器强设为 `scrollbar-width: thin` 以保留可用拖拽目标）；配 `@media (prefers-contrast: more)` 黑白高对比覆写，并将 `::-webkit-scrollbar` 严格包裹在 `@supports not (scrollbar-color: auto)` 内（并复位 `scrollbar-width: auto`）。
6. **不透明 `iframe` 沙箱主题桥协议（可选）**：当报告或快照运行在无 `allow-same-origin` 的 `sandbox="allow-scripts"` iframe 中时，宿主首帧注入 `data-theme="light|dark"` 并在主题切换时经 `postMessage` 推送白名单主题值（校验 `e.source === window.parent`）；iframe 内保留 `@media (prefers-color-scheme: dark) { :root:not([data-theme]) }` 作为独立打开兜底。

## 5. 从 Sage `v1.0`（`#c3ccb6`）迁移指南

| 旧模式（`v1.0` 已淘汰） | 新模式（`v1.2.0` Warm Linen） |
|---|---|
| `data-palette="sage"`（默认豆沙绿画布） | `data-palette="warm-linen"`（加载 [warm-linen.css](../examples/warm-linen.css)） |
| `#c3ccb6` / `#d8dfcf` / `#b8c2ab` | `#efede7` / `#f7f6f2` / `#e6e4dc` |
| `#2a78d6` 蓝色焦点环 | `#336447` 鼠尾草焦点环 + `#2d583e` 主操作色 |
| `#fab219` / `#d03b3b` 直接作文字 | `#8a5600` (`warning-text`) / `#b22929` (`critical-text`) |
| 未校准 `s1..s5` / `other` | 使用 `warm-linen.json` 的 `dataColors.light` / `dark` |
| 硬编码 `oklch()` 无回退 | 以 `hex`/`rgba` 为权威值，禁止与中性色做 `color-mix(in oklch, ...)` |

如需临时对比或维持存量项目不变，保留 `data-palette="sage"` 即可；如需更冷的灰白与可选大卡片石纹，见 [ASH_MARBLE.md](ASH_MARBLE.md)。燕麦暖石与石墨暖灰提供可显式选择的中明度暖色方案，见[中明度预设](MID_TONES.md)。

## 6. 验证与边界

```bash
python3 scripts/validate_ash_marble.py .
ASH_MARBLE_CHROMIUM=/usr/bin/google-chrome python3 tests/test_ash_marble_browser.py
node --check examples/ash-marble-demo.js
git diff --check
```

覆盖矩阵与修正记录见 [AUDIT-0004](audits/AUDIT-0004-warm-linen-2026-12-23.md)。未声称完成：真实字体文件加载与授权、Firefox/WebKit 实测、读屏软件与真机触摸设备验收、业务应用生产接入认证。
