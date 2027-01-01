#!/usr/bin/env python3
"""Validate the Sage palette references with Python's standard library.

Usage: python3 scripts/validate_ash_marble.py [repo] [--baseline-ref REF]
The baseline defaults to the original v1.0.0 commit; git is used only locally.
This is not a full accessibility or production-component certification.
"""
from __future__ import annotations

import argparse
from html.parser import HTMLParser
import json
import math
from pathlib import Path
import re
import subprocess
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree as ET

BASELINE = "8fd7d2de97d508cc030be289ea33d92cc7835645"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def luminance(color: str) -> float:
    components = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    linear = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in components]
    return sum(x * weight for x, weight in zip(linear, [.2126, .7152, .0722]))


def contrast(first: str, second: str) -> float:
    high, low = sorted([luminance(first), luminance(second)], reverse=True)
    return (high + .05) / (low + .05)


def blend(foreground: str, background: str, alpha: float) -> str:
    # Conservative integer rounding: floor reduces the light background luminance.
    return "#" + "".join(f"{math.floor(int(foreground[i:i + 2], 16) * alpha + int(background[i:i + 2], 16) * (1 - alpha)):02x}" for i in (1, 3, 5))


def css_values(css: str, selector: str) -> dict[str, str]:
    block = re.search(re.escape(selector) + r"\s*\{([^{}]*)\}", css)
    require(block is not None, f"Missing CSS selector: {selector}")
    return dict(re.findall(r"--([\w-]+)\s*:\s*([^;]+);", block.group(1)))


def normalize(value: str) -> str:
    return re.sub(r"(?<![\w.])0(?=\.\d)", "", re.sub(r"\s+", "", value).lower())


class Markup(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.ids: list[str] = []
        self.refs: list[str] = []
        self.label_refs: list[str] = []
        self.buttons: list[dict[str, str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        if values.get("id"):
            self.ids.append(values["id"])
        for attr in ["href", "src"]:
            if values.get(attr):
                self.refs.append(values[attr])
        for attr in ["aria-labelledby", "aria-describedby"]:
            if values.get(attr):
                self.label_refs.extend(values[attr].split())
        if tag == "button":
            self.buttons.append(values)

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)


def local_reference(repo: Path, source: Path, reference: str) -> Path | None:
    url = urlsplit(reference)
    if url.scheme or url.netloc:
        return None
    target = (source.parent / unquote(url.path)).resolve() if url.path else source.resolve()
    require(target.is_relative_to(repo), f"Reference escapes repository: {source}: {reference}")
    require(target.is_file(), f"Missing reference: {source.relative_to(repo)} -> {reference}")
    return target


def markdown_slug(heading: str) -> str:
    heading = re.sub(r"[^\w -]", "", heading.strip().lower())
    return heading.replace(" ", "-")


def validate_mid_tones(repo: Path, mid: dict, cycle: list[str]) -> None:
    require(mid["themeCompatibility"]["existingCycle"] == cycle, "Mid-tone theme cycle drift")
    schemes = {"oat-stone": "light", "warm-graphite": "dark"}
    require(mid["palettes"].keys() == schemes.keys(), "Unexpected mid-tone preset IDs")
    css = (repo / "examples/mid-tones.css").read_text(encoding="utf-8")
    for name, scheme in schemes.items():
        preset = mid["palettes"][name]
        colors, data = preset["colors"], preset["dataColors"]
        reading, floating = preset["readingAccents"], preset["floatingChrome"]
        selector = f':root[data-palette="{name}"]'
        require(preset["colorScheme"] == scheme, f"{name} JSON color-scheme mismatch")
        require(re.search(re.escape(selector) + rf"\s*\{{\s*color-scheme: {scheme};", css) is not None,
                f"{name} CSS color-scheme mismatch")
        values = css_values(css, selector)
        series = ["s1", "s2", "s3", "s4", "s5", "other"]
        expected = colors | {key: data[key] for key in series} | {
            "data-prior-period": data["priorPeriod"],
            "data-prior-border": data["priorBorder"],
            "data-current-period": data["currentPeriod"],
            "edge-hi": floating["edgeHighlight"],
            "glass-mix": f'{floating["glassMixPercent"]}%',
        }
        for key, color in reading["inlineCode"].items():
            expected[f"inline-code-{key}"] = color
        for key, color in reading["syntax"].items():
            expected[f"code-{key}"] = color
        for ramp in ["seq", "heat"]:
            steps = data[ramp]
            require(len(steps) == 8 and steps[0] == colors["surface-2"], f"{name}.{ramp} length or zero slot mismatch")
            lightness = [luminance(color) for color in steps]
            ordered = sorted(set(lightness), reverse=scheme == "light")
            require(lightness == ordered, f"{name}.{ramp} must be strictly monotonic")
            require(min(contrast(steps[5], bg) for bg in (colors["surface-1"], steps[1])) >= 3,
                    f"{name}.{ramp} meter contrast < 3:1")
            expected.update({f"{ramp}-{index}": color for index, color in enumerate(steps)})
        for key, value in expected.items():
            require(normalize(values.get(key, "")) == normalize(value), f"{name}.{key} CSS/token mismatch")

        content = ["page", "surface-1", "surface-2"]
        ink = ["ink-1", "ink-2", "ink-3"]
        status_text = ["good-text", "warning-text", "critical-text", "running", "advisory-text"]
        pairs = [
            (key, bg, 4.5) for key in ink + status_text for bg in content
        ] + [
            (key, "popover", 4.5) for key in ink
        ] + [
            (key, "accent", 4.5) for key in ["ink-1", "ink-2"]
        ] + [
            (key, bg, 3) for key in ["good", "warning", "critical", "advisory", "scrollbar-thumb"] for bg in content
        ] + [
            ("focus", bg, 3) for bg in content + ["popover", "accent"]
        ] + [
            ("primary", "page", 4.5), ("primary-foreground", "primary", 4.5),
            ("role-tint-fg", "role-tint", 4.5), ("critical-foreground", "critical", 4.5),
        ]
        for text, bg, threshold in pairs:
            require(contrast(colors[text], colors[bg]) >= threshold, f"{name}.{text} on {bg} < {threshold}:1")
        for key, color in reading["inlineCode"].items():
            require(min(contrast(color, colors[bg]) for bg in content) >= 4.5, f"{name} inline code {key} < 4.5:1")
        for key, color in reading["syntax"].items():
            require(contrast(color, colors["surface-2"]) >= 4.5, f"{name} code syntax {key} < 4.5:1")
        min_bar = min(contrast(data[key], colors[bg]) for key in series for bg in ("surface-1", "surface-2"))
        require(min_bar >= 3, f"{name} chart series < 3:1")
        require(contrast(colors["surface-1"], data["priorBorder"]) >= 3, f"{name} prior outline vs card < 3:1")
        require(contrast(data["priorPeriod"], data["priorBorder"]) >= 3, f"{name} prior outline vs fill < 3:1")
        require(contrast(data["priorPeriod"], data["currentPeriod"]) >= 3, f"{name} current vs prior fill < 3:1")
        print(f"PASS: {name} fixed scheme, CSS/tokens, type/focus/scrollbar and charts; min bar/track {min_bar:.3f}:1")


def validate(repo: Path, baseline_ref: str) -> None:
    base_path = repo / "tokens/design-tokens.json"
    basic = json.loads(base_path.read_text(encoding="utf-8"))
    ash = json.loads((repo / "tokens/ash-marble.json").read_text(encoding="utf-8"))
    warm = json.loads((repo / "tokens/warm-linen.json").read_text(encoding="utf-8"))
    mid = json.loads((repo / "tokens/mid-tones.json").read_text(encoding="utf-8"))
    require(basic["version"] == ash["version"] == warm["version"] == mid["version"], "Version mismatch")
    result = subprocess.run(["git", "-C", str(repo), "show", baseline_ref + ":tokens/design-tokens.json"], capture_output=True, text=True)
    require(result.returncode == 0, "Original baseline commit unavailable; use a full clone or --baseline-ref with the original v1.0.0 ref")
    original = json.loads(result.stdout)
    comparison = dict(basic)
    comparison["version"] = original["version"]
    require(comparison == original, "Baseline tokens changed beyond the version field")
    require(set(ash["tones"]) == {"pale", "gray"}, "Invalid tone set")
    require(ash["defaultTone"] == "pale", "Default tone mismatch")
    require(ash["material"]["default"] == "marble", "Default material mismatch")
    require(ash["themeCompatibility"]["existingCycle"] == basic["theme"]["cycle"], "Theme cycle drift")
    require(ash["themeCompatibility"]["applyTonesWhenResolvedMode"] == "light", "Ash must be light-only")
    print("PASS: complete v1.0.0 baseline unchanged except version; mode/tone/material contracts")
    validate_mid_tones(repo, mid, basic["theme"]["cycle"])

    css = (repo / "examples/ash-marble.css").read_text(encoding="utf-8")
    host = (repo / "examples/ash-marble-demo.css").read_text(encoding="utf-8")
    require(set(ash["dataColors"]["byTone"]) == {"pale", "gray"}, "Missing per-tone dataColors.byTone")
    default_dc = ash["dataColors"]["byTone"][ash["defaultTone"]]
    for key in ["s1", "s2", "s3", "s4", "s5", "other", "priorPeriod", "priorBorder", "currentPeriod", "seq", "heat"]:
        require(ash["dataColors"][key] == default_dc[key], f"Top-level dataColors.{key} out of sync with default tone")
    for base_sel in [
        ':root[data-palette="ash-marble"][data-resolved-theme="light"]',
        ':root[data-palette="ash-marble"]:not([data-resolved-theme])',
    ]:
        pale = css_values(css, base_sel)
        gray = pale | css_values(css, base_sel + '[data-ash-tone="gray"]')
        for tone, values in [("pale", pale), ("gray", gray)]:
            tone_dc = ash["dataColors"]["byTone"][tone]
            for name, color in ash["tones"][tone].items():
                require(normalize(values[name]) == normalize(color), f"CSS/token mismatch ({base_sel}): {tone}.{name}")
            for name in ["s1", "s2", "s3", "s4", "s5", "other"]:
                require(normalize(values[name]) == normalize(tone_dc[name]), f"Data token mismatch: {tone}.{name}")
                require(values["data-" + name] == "var(--" + name + ")", f"Data alias mismatch: {tone}.{name}")
            require(normalize(values["accent-hero"]) == normalize(ash["accents"]["heroMetric"]), "Hero accent mismatch")
            require(normalize(values["accent-secondary"]) == normalize(ash["accents"]["secondaryMetric"]), "Secondary accent mismatch")
            require(normalize(values["data-prior-period"]) == normalize(tone_dc["priorPeriod"]), f"Prior period mismatch: {tone}")
            require(normalize(values["data-prior-border"]) == normalize(tone_dc["priorBorder"]), f"Prior border mismatch: {tone}")
            require(normalize(values["data-current-period"]) == normalize(tone_dc["currentPeriod"]), f"Current period mismatch: {tone}")
            for ramp in ["seq", "heat"]:
                require(len(tone_dc[ramp]) == 8, f"{tone}.{ramp} must have 8 steps")
                for idx, hex_val in enumerate(tone_dc[ramp]):
                    require(normalize(values[f"{ramp}-{idx}"]) == normalize(hex_val), f"Ramp CSS mismatch: {tone}.{ramp}-{idx}")
    for mode, values in [("light", css_values(host, ":root")), ("dark", css_values(host, ':root[data-resolved-theme="dark"]'))]:
        for name in ["page", "surface-1", "surface-2", "ink-1", "ink-2", "ink-3", "grid", "axis", "hairline", "wash", "focus", "s1", "s2", "s3", "s4", "s5", "other"]:
            require(normalize(values[name]) == normalize(basic["colors"][mode][name]), f"Demo base token mismatch: {mode}.{name}")
    print("PASS: every overlay color/alias/ramp (including no-JS light fallback) and demo base CSS agrees with JSON")

    wl_css = (repo / "examples/warm-linen.css").read_text(encoding="utf-8")
    require("oklch(" not in wl_css.lower(), "warm-linen.css must keep hex/rgba baseline without bare oklch()")
    require("color-mix(in oklch" not in wl_css.lower(), "Avoid color-mix(in oklch) with neutrals")
    require("scrollbar-width: thin" not in wl_css, "Do not force scrollbar-width: thin on scrollable areas")
    require("@media (prefers-contrast: more)" in wl_css, "Missing prefers-contrast: more scrollbar override")
    require("@supports not (scrollbar-color: auto)" in wl_css, "Missing @supports not scrollbar fallback")
    wl_shared = css_values(wl_css, ':root[data-palette="warm-linen"]')
    for mode, selectors in [
        ("light", [':root[data-palette="warm-linen"][data-resolved-theme="light"]', ':root[data-palette="warm-linen"]:not([data-resolved-theme])']),
        ("dark", [':root[data-palette="warm-linen"][data-resolved-theme="dark"]', ':root[data-palette="warm-linen"]:not([data-resolved-theme="light"])']),
    ]:
        palette = warm[mode]
        dc = warm["dataColors"][mode]
        for sel in selectors:
            values = wl_shared | css_values(wl_css, sel)
            for name, color in palette.items():
                require(normalize(values[name]) == normalize(color), f"Warm Linen CSS/token mismatch ({sel}): {name}")
            for name in ["s1", "s2", "s3", "s4", "s5", "other"]:
                require(normalize(values[name]) == normalize(dc[name]), f"Warm Linen data mismatch ({sel}): {name}")
                require(values["data-" + name] == "var(--" + name + ")", f"Warm Linen data alias mismatch: {name}")
            require(normalize(values["data-prior-period"]) == normalize(dc["priorPeriod"]), f"Warm Linen priorPeriod mismatch: {mode}")
            require(normalize(values["data-prior-border"]) == normalize(dc["priorBorder"]), f"Warm Linen priorBorder mismatch: {mode}")
            require(normalize(values["data-current-period"]) == normalize(dc["currentPeriod"]), f"Warm Linen currentPeriod mismatch: {mode}")
            for ramp in ["seq", "heat"]:
                require(len(dc[ramp]) == 8, f"Warm Linen {mode}.{ramp} must have 8 steps")
                for idx, hex_val in enumerate(dc[ramp]):
                    require(normalize(values[f"{ramp}-{idx}"]) == normalize(hex_val), f"Warm Linen ramp mismatch: {mode}.{ramp}-{idx}")
        text_keys = ["ink-1", "ink-2", "ink-3", "primary", "focus", "good-text", "warning-text", "critical-text", "running", "advisory"]
        if mode == "light":
            text_keys.append("good")
            text_keys.append("warning")
        text_ratios = []
        for key in text_keys:
            for bg in ["page", "surface-1", "surface-2"]:
                ratio = contrast(palette[key], palette[bg])
                text_ratios.append(ratio)
                require(ratio >= 4.5, f"Warm Linen text contrast failed: {mode}.{key} on {bg}: {ratio:.3f}")
        require(contrast(palette["primary-foreground"], palette["primary"]) >= 4.5, f"Warm Linen primary-fg contrast failed: {mode}")
        require(contrast(palette["role-tint-fg"], palette["role-tint"]) >= 4.5, f"Warm Linen role-tint-fg contrast failed: {mode}")
        require(contrast(palette["accent-hero"], palette["page"]) >= 4.5, f"Warm Linen hero contrast failed: {mode}")
        for key in ["critical", "scrollbar-thumb"]:
            for bg in ["page", "surface-1", "surface-2"]:
                ratio = contrast(palette[key], palette[bg])
                require(ratio >= 3.0, f"Warm Linen non-text contrast failed: {mode}.{key} on {bg}: {ratio:.3f}")
        if mode == "light":
            require(contrast(palette["surface-2"], palette["surface-1"]) >= 1.15, "Warm Linen light track/card contrast < 1.15")
            require(contrast(palette["axis"], palette["surface-1"]) >= 3.0, "Warm Linen light axis contrast < 3:1")
            for name, hx in warm["readingAccents"]["inlineCode"]["light"].items():
                if isinstance(hx, str) and hx.startswith("#"):
                    for bg in ["page", "surface-1", "surface-2"]:
                        require(contrast(hx, palette[bg]) >= 4.5, f"Warm Linen inlineCode.{name} contrast failed on {bg}")
        bar_ratios = []
        for series in ["s1", "s2", "s3", "s4", "s5", "other"]:
            for bg in ["surface-1", "surface-2"]:
                r = contrast(dc[series], palette[bg])
                bar_ratios.append(r)
                require(r >= 3.0, f"Warm Linen bar contrast failed: {mode}.{series} on {bg}: {r:.3f}")
        require(contrast(dc["priorBorder"], palette["surface-1"]) >= 3.0, f"Warm Linen priorBorder vs card < 3:1: {mode}")
        require(contrast(dc["priorBorder"], dc["priorPeriod"]) >= 3.0, f"Warm Linen priorBorder vs fill < 3:1: {mode}")
        require(contrast(dc["currentPeriod"], dc["priorPeriod"]) >= 3.0, f"Warm Linen current vs prior fill < 3:1: {mode}")
        for ramp in ["seq", "heat"]:
            steps = dc[ramp]
            require(normalize(steps[0]) == normalize(palette["surface-2"]), f"Warm Linen {mode}.{ramp}[0] must match surface-2")
            lums = [luminance(c) for c in steps]
            if mode == "light":
                require(all(lums[i] > lums[i + 1] for i in range(len(lums) - 1)), f"Warm Linen light {ramp} must strictly decrease")
            else:
                require(all(lums[i] < lums[i + 1] for i in range(len(lums) - 1)), f"Warm Linen dark {ramp} must strictly increase")
        require(contrast(dc["seq"][5], palette["surface-1"]) >= 3.0 and contrast(dc["seq"][5], dc["seq"][1]) >= 3.0, f"Warm Linen meter seq contrast failed: {mode}")
        print(f"PASS: warm-linen {mode} tokens/CSS/bars/ramps; min text {min(text_ratios):.3f}:1, min bar/track {min(bar_ratios):.3f}:1")

    selector = ':root[data-palette="ash-marble"][data-resolved-theme="light"]'
    material = ash["material"]["marble"]
    opacity = material["opacity"]
    require(0 < opacity <= .12, "Texture opacity exceeds the reviewed cap")
    texture_block = re.search(re.escape(selector + " .ash-marble-card::before") + r"\s*\{([^{}]*)\}", css).group(1)
    require(float(re.search(r"opacity:\s*([\d.]+)", texture_block).group(1)) == opacity, "CSS/material opacity mismatch")
    require("pointer-events: none" in texture_block and "border-radius: inherit" in texture_block and "z-index: -1" in texture_block, "Texture layer/pointer geometry missing")
    require(".ash-marble-card > *" not in css, "Recipe must not override all host child positions")
    require("overflow: hidden" not in css, "Recipe must not clip card focus/overlays")
    svg_path = local_reference(repo, repo / "tokens/ash-marble.json", material["asset"])
    texture = ET.parse(svg_path).getroot()
    require(not list(texture.iter("{http://www.w3.org/2000/svg}script")), "Unexpected script in decorative SVG")
    ns = "{http://www.w3.org/2000/svg}"
    require([child.tag for child in texture] == [ns + "defs", ns + "g"], "New SVG drawing structure requires a revised alpha bound")
    require(all(not any(key == "style" or key.lower().startswith("on") or key.endswith("href") for key in node.attrib) for node in texture.iter()), "Unexpected SVG style/event/external reference")
    paths = list(texture.iter(ns + "path"))
    require(len(paths) == 7 and all("opacity" in path.attrib for path in paths), "New SVG paths require a revised alpha bound")
    max_alpha = 1 - math.prod(1 - float(path.attrib.get("opacity", "1")) for path in paths)
    require(all("stroke" not in path.attrib for path in paths), "New stroke colors need a revised contrast bound")
    group = texture.find("{http://www.w3.org/2000/svg}g")
    require(group is not None and group.attrib.get("stroke") == "#71808A", "Unexpected vein stroke")
    require(all(node.tag == ns + "path" for node in group) and "opacity" not in group.attrib, "Unexpected SVG compositing")
    filters = list(texture.iter(ns + "filter"))
    require(len(filters) == 1 and [node.tag for node in filters[0]] == [ns + "feTurbulence", ns + "feDisplacementMap"], "New SVG filter requires a revised alpha bound")
    require(filters[0][1].attrib.get("in") == "SourceGraphic", "Unexpected SVG filter input")
    for tone, colors in ash["tones"].items():
        ratios = []
        for ink in ["ink-1", "ink-2", "ink-3"]:
            for background in ["page", "surface-1"]:
                ratio = contrast(colors[ink], colors[background])
                require(ratio >= 4.5, f"Text contrast failed: {tone}.{ink} on {background}: {ratio:.3f}")
        for ink in ["ink-1", "ink-2"]:
            require(contrast(colors[ink], colors["surface-2"]) >= 4.5, f"Control text contrast failed: {tone}.{ink}")
        # All SVG paths overlapping is an intentionally conservative source-over bound.
        darkest = blend(group.attrib["stroke"], colors["surface-1"], max_alpha * opacity)
        for ink in ["ink-1", "ink-2", "ink-3"]:
            ratio = contrast(colors[ink], darkest)
            ratios.append(ratio)
            require(ratio >= 4.5, f"Text contrast failed after texture: {tone}.{ink}: {ratio:.3f}")
        require(contrast(ash["accents"]["heroMetric"], colors["page"]) >= 4.5, f"Hero contrast failed: {tone}")
        require(contrast(colors["surface-2"], colors["surface-1"]) >= 1.15, f"Track/card contrast too weak: {tone}")
        tone_dc = ash["dataColors"]["byTone"][tone]
        bar_ratios = []
        for series in ["s1", "s2", "s3", "s4", "s5", "other"]:
            for bg_name, bg_hex in [("surface-1", colors["surface-1"]), ("textured-card", darkest), ("surface-2", colors["surface-2"])]:
                r = contrast(tone_dc[series], bg_hex)
                bar_ratios.append(r)
                require(r >= 3.0, f"Bar non-text contrast failed: {tone}.{series} on {bg_name}: {r:.3f}")
        require(contrast(tone_dc["priorBorder"], colors["surface-1"]) >= 3.0, f"Prior bar border vs card < 3:1: {tone}")
        require(contrast(tone_dc["priorBorder"], tone_dc["priorPeriod"]) >= 3.0, f"Prior bar border vs fill < 3:1: {tone}")
        require(contrast(tone_dc["currentPeriod"], tone_dc["priorPeriod"]) >= 3.0, f"Current vs prior bar fill < 3:1: {tone}")
        for ramp in ["seq", "heat"]:
            steps = tone_dc[ramp]
            require(normalize(steps[0]) == normalize(colors["surface-2"]), f"{tone}.{ramp}[0] must match surface-2")
            lums = [luminance(c) for c in steps]
            require(all(lums[i] > lums[i + 1] for i in range(len(lums) - 1)), f"{tone}.{ramp} luminance must strictly decrease")
        require(contrast(tone_dc["seq"][5], colors["surface-1"]) >= 3.0 and contrast(tone_dc["seq"][5], tone_dc["seq"][1]) >= 3.0, f"Meter seq contrast failed: {tone}")
        print(f"PASS: {tone} text/control/hero/bar/ramp colors; min textured ink {min(ratios):.3f}:1, min bar/track {min(bar_ratios):.3f}:1")

    links = 0
    for source in [repo / "README.md", *sorted((repo / "docs").rglob("*.md"))]:
        content = source.read_text(encoding="utf-8")
        lines = []
        fence = None
        for line in content.splitlines():
            match = re.match(r"\s*(`{3,}|~{3,})", line)
            if match:
                marker = match.group(1)
                if fence is None:
                    fence = marker
                elif marker[0] == fence[0] and len(marker) >= len(fence):
                    fence = None
            elif fence is None:
                lines.append(line)
        require(fence is None, f"Unclosed Markdown fence: {source}")
        for reference in re.findall(r"\[[^\]]*\]\(([^\s)]+)\)", "\n".join(lines)):
            target = local_reference(repo, source, reference)
            if target and urlsplit(reference).fragment and target.suffix == ".md":
                slugs = [markdown_slug(h) for h in re.findall(r"^#{1,6}\s+(.+)$", target.read_text(encoding="utf-8"), re.M)]
                require(unquote(urlsplit(reference).fragment) in slugs, f"Missing Markdown anchor: {reference}")
            links += 1
    html_path = repo / "examples/ash-marble-demo.html"
    html = html_path.read_text(encoding="utf-8")
    markup = Markup()
    markup.feed(html)
    require(len(set(markup.ids)) == len(markup.ids), "Duplicate HTML IDs")
    require(set(markup.label_refs) <= set(markup.ids), "Broken ARIA ID references")
    require(all(button.get("type") == "button" for button in markup.buttons), "Button missing explicit type")
    for reference in markup.refs:
        require(local_reference(repo, html_path, reference) is not None, "Demo must not require remote assets")
    for source in (repo / "examples").glob("*.css"):
        style_text = source.read_text(encoding="utf-8")
        require("@layer base, theme, components, utilities;" in style_text, f"Missing cascade layer order in {source.name}")
        require(re.search(r"font-size\s*:\s*[\d.]+px", style_text) is None, f"Hardcoded px font-size in {source.name}")
        require(re.search(r"^\s*\*\s*\{", style_text, re.M) is None, f"Global * reset in {source.name}")
        for reference in re.findall(r"url\([\"']?([^\"')]+)", style_text):
            require(local_reference(repo, source, reference) is not None, "Demo CSS must not require remote assets")
    js = (repo / "examples/ash-marble-demo.js").read_text(encoding="utf-8")
    require(not any(pattern in js for pattern in [".innerHTML", "insertAdjacentHTML", "eval(", "fetch(", "XMLHttpRequest"]), "Unexpected unsafe DOM/network API in demo")
    require("演示数据" in html and "fallback" in html and "scope=\"col\"" in html, "Demo evidence/data/table boundary missing")
    require('<meta name="text-scale" content="scale">' in html and '<meta name="color-scheme" content="light dark">' in html, "Missing text-scale or color-scheme meta tag")
    require('data-palette="warm-linen"' in html and 'href="warm-linen.css"' in html, "Demo must default to warm-linen and link warm-linen.css")
    require(f'v{basic["version"]}' in html, "Demo version mismatch")
    require('href="mid-tones.css"' in html, "Demo missing mid-tones.css")
    palette_buttons = {button.get("data-palette-choice") for button in markup.buttons}
    require(mid["palettes"].keys() <= palette_buttons, "Demo missing mid-tone palette buttons")
    require('role="toolbar"' in html and 'focusgroup="toolbar wrap"' in html, "Missing composite toolbar semantics")
    paradigm = (repo / "docs/DESIGN_PARADIGM.md").read_text(encoding="utf-8")
    require(re.findall(r"^## (\d+)\.", paradigm, re.M) == [str(i) for i in range(1, 16)], "Baseline 15-section coverage changed")
    print(f"PASS: {links} Markdown links/anchors, fences, HTML/ARIA IDs, local assets, safe demo DOM and all 15 baseline sections")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", nargs="?", default=".", type=Path)
    parser.add_argument("--baseline-ref", default=BASELINE)
    args = parser.parse_args()
    validate(args.repo.resolve(), args.baseline_ref)


if __name__ == "__main__":
    main()
