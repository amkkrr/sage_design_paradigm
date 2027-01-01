# 燕麦暖石与石墨暖灰 · 中明度可选主题

从 Hermes WebUI `v544` 提取的两套可选预设，自 Sage `1.3.0` 提供。[设计范式](DESIGN_PARADIGM.md) · [推荐默认 Warm Linen](WARM_LINEN.md) · [来源记录](EXTRACTION_NOTES.md#9-中明度配色回流130) · [JSON token](../tokens/mid-tones.json) · [CSS 配方](../examples/mid-tones.css) · [离线预览](../examples/ash-marble-demo.html)

## 1. 表面与角色色

**Oat Stone（燕麦暖石）**用暖灰褐画布、较浅的卡片和深墨文字，适合希望降低浅色画布亮度的界面。**Warm Graphite（石墨暖灰）**用暖石墨画布、略亮的卡片和暖白文字，适合需要中灰背景的深色界面。两套都使用纯色表面和四边 `1px` 细框。松绿分配给主操作、焦点、单个主要 KPI 与少量突出面，控制在界面面积的 10% 以内。

| Sage token | 燕麦暖石（`light`） | 石墨暖灰（`dark`） | 用途 |
|---|---|---|---|
| `desktop-backdrop` | `#aba498` | `#3d3b37` | 桌面背景底板 |
| `page` | `#bdb6ab` | `#4c4a46` | 画布 |
| `surface-1` | `#d3cdc3` | `#575550` | 卡片与独立输入框 |
| `surface-2` | `#b0aa9f` | `#3e3d39` | 沉底槽、图表轨道与代码块 |
| `popover` | `#d9d3c9` | `#5d5b56` | 不透明浮层底色 |
| `accent` | `#a7a095` | `#63615b` | 中性悬停或选中底色，配 `ink-1` 或 `ink-2` |
| `ink-1` / `ink-2` / `ink-3` | `#141816` / `#262c28` / `#333935` | `#faf9f5` / `#e2dfd7` / `#dbd8d0` | 正文、次级文字与说明 |
| `primary` / `primary-foreground` | `#16482d` / `#f6f4ee` | `#a8ddb2` / `#141f18` | 松绿主操作与按钮文字 |
| `focus` | `#1e5436` | `#9bd4a9` | 键盘焦点环 |
| `role-tint` / `role-tint-fg` | `#a3b3a7` / `#0f241c` | `#546d5f` / `#ffffff` | 少量带标签的突出面 |
| `scrollbar-thumb` | `#544f47` | `#b4b0aa` | 可见滚动条滑块 |

`page`、`desktop-backdrop`、`surface-1`、`surface-2` 分别对应 Hermes 的 `--background`、`--canvas-1b`、`--card`、`--muted`。松绿、焦点环、角色底色与滚动条的原始 `oklch()` 已转换到 8 位 sRGB，JSON 和 CSS 使用相同的 `hex`／`rgba` 值。

卡片内的次级底槽使用 `surface-2` 建立层级。状态小字在画布、卡片和沉底槽上使用 `good-text`、`warning-text`、`critical-text` 与 `advisory-text`，并配文字标签或可识别图标。燕麦暖石保留 Hermes 的原始状态色给图形和强调边框，给小字配更深的同色系值。代码块使用 `surface-2` 和 `code-*`，行内可用赤陶或梅紫文字。石墨暖灰的行内代码胶囊也使用 `surface-2`。轻玻璃参数仅供浮层，普通内容卡片使用不透明表面。

## 2. 看板图表

分类色 `s1…s5` 与 `other` 按两套卡片和沉底槽校准。上期柱使用带描边的 `priorPeriod`，本期柱使用实心 `currentPeriod`。`seq` 和 `heat` 各有八档，零档取 `surface-2`，其余档在燕麦暖石中逐步加深，在石墨暖灰中逐步变亮。短文本标签、图例和精确值表格共同表达数据。

图表色、网格、悬停叠色与燕麦暖石的状态小字是 Sage 对看板的适配。界面松绿角色色、数据分类色及状态色各有独立语义。

## 3. 接入

1. 在主题层加载 `mid-tones.css`。沿用 `@layer base, theme, components, utilities;`，组件通过语义 token 取色。
2. 显式选择燕麦暖石时，在 `<html>` 设置 `data-palette="oat-stone"` 和浅色 `color-scheme`。选择石墨暖灰时设置 `data-palette="warm-graphite"` 和深色 `color-scheme`。CSS 配方会按 `data-palette` 设置根节点的 `color-scheme`，首帧脚本可同步 `<meta name="color-scheme">`。
3. 沿用 `auto → light → dark → auto` 处理标准主题。单独保存所选配色，切回标准主题时恢复先前保存的模式。离线示例会显示固定浅色或固定深色，自动模式根据系统偏好解析到标准主题。
4. 测试键盘焦点、前景与实际使用的表面、滚动条与系统强制颜色。极简细边框负责装饰分层，交互状态使用清晰的焦点环、标签或形状。

## 4. 验证

| sRGB 对比度 | 燕麦暖石 | 石墨暖灰 |
|---|---:|---:|
| 正文对画布 / 卡片 | 8.91 / 11.34 | 8.39 / 7.07 |
| 主操作文字对按钮底色 | 9.55 | 11.02 |
| 突出面文字对角色底色 | 7.42 | 5.63 |
| 图表分类色对卡片及沉底槽的最低值 | 3.15 | 3.27 |

```bash
python3 scripts/validate_ash_marble.py .
ASH_MARBLE_CHROMIUM=/usr/bin/google-chrome python3 tests/test_ash_marble_browser.py
node --check examples/ash-marble-demo.js
```

静态验证覆盖 JSON 与 CSS 一致性、文字与主要交互色、图表对比度和色阶。Chromium 验证覆盖离线示例的主题切换、模式恢复、强制颜色与布局。接入项目仍需在其字体、浏览器、设备和实际组件上验收。
