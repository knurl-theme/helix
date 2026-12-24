#!/usr/bin/env python3
"""Fill src/palette.toml with each accent from palette.json, and write the Helix themes.

Every theme styles the same scopes, from src/theme.toml, so knurl_poster_light holds them and the others inherit it and
only bring their own palette."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent


def blend(hex_color, page):
    """The color seen when a hex, possibly with transparency, lies over the page."""
    channels = [int(hex_color[i : i + 2], 16) / 255 for i in range(1, len(hex_color), 2)]
    alpha = channels.pop() if len(channels) == 4 else 1
    return [c * alpha + p * (1 - alpha) for c, p in zip(channels, page)]


def contrast(a, b):
    def luminance(rgb):
        r, g, b = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
        return 0.2126 * r + 0.7152 * g + 0.0722 * b

    low, high = sorted((luminance(a), luminance(b)))
    return (high + 0.05) / (low + 0.05)


def check(name, text, background, least, page="#000000"):
    page = blend(page, [0, 0, 0])
    ratio = contrast(blend(text, page), blend(background, page))
    if ratio < least:
        raise SystemExit(f"{name} is only {ratio:.2f}:1, below {least}")


def variants():
    """Every accent in light and dark: its name, accent, mode and colors."""
    palette = json.loads((ROOT / "palette.json").read_text())
    roles = json.loads((ROOT / "src/roles.json").read_text())
    for accent, modes in palette["accent"].items():
        for mode, shades in modes.items():
            colors = {f"gray-{step}": color["hex"] for step, color in palette["gray"].items()}
            colors |= {name: color["hex"] for name, color in shades.items()}
            colors |= {name: color[mode]["hex"] for name, color in palette["signal"].items()}
            colors["highlight"] = palette["highlight"][mode]["hex"]
            # A role names another color, or is a hex of its own.
            colors |= {role: colors.get(value, value) for role, value in roles[mode].items()}
            yield f"Knurl {accent.title()} {mode.title()}", accent, mode, colors


def solid(color, page):
    """Helix has no transparency, so mix a see-through color with the page."""
    return "#" + "".join(f"{round(c * 255):02x}" for c in blend(color, blend(page, [0, 0, 0])))


def fill(template, colors):
    """Replace {name} with a color, and {name}66 with that color at 40% over the page."""
    page = colors["editor"]
    return re.sub(r"\{([a-z0-9-]+)\}([0-9a-f]{2})?", lambda match: solid(colors[match[1]] + (match[2] or ""), page), template)


BASE = "knurl_poster_light"
HEADER = """# Author : Knurl <3000809+campfireshuffle@users.noreply.github.com>
# License: MIT
# {name}, from https://github.com/knurl-theme/helix. Mid-century modernism for the working desk.
"""
# What code can sit on, and the least WCAG contrast every token must keep there.
BEHIND_CODE = {"editor": 4.5, "cursorline": 4.5, "selection": 4}
# Signal colors mark changed lines in a diff rather than tokens in code, so they may go a little lower on a selection.
SIGNALS = {"red", "orange", "yellow", "green", "cyan", "blue"}
UI_TEXT = [("text", "chrome"), ("faint", "chrome"), ("quiet", "chrome"), ("text", "popup"), ("faint", "popup"), ("link", "popup"),
           ("heading", "picked"), ("link", "picked"), ("heading", "mode"), ("on-fill", "fill"), ("heading", "selection"), ("editor", "cursor")]

scopes = (ROOT / "src/theme.toml").read_text()
template = (ROOT / "src/palette.toml").read_text()
code = scopes[: scopes.index("# Interface")]
(ROOT / "themes").mkdir(exist_ok=True)
for name, accent, mode, colors in variants():
    palette = fill(template, colors)
    look = dict(re.findall(r'^([a-z-]+) = "(#\w+)"$', palette, re.M))
    used = set(re.findall(r'(?:= |fg = |bg = |color = |\[|, )"([a-z-]+)"', re.sub(r'(modifiers = \[.*?\]|style = "\w+")', "", scopes)))
    if used != set(look):
        raise SystemExit(f"Colors used and defined differ: {used ^ set(look)}")
    for token in sorted(set(re.findall(r'(?:^"?[\w.]+"? = |fg = )"([a-z-]+)"', code, re.M))):
        for behind, least in BEHIND_CODE.items():
            check(f"{name}: {token} on {behind}", look[token], look[behind], min(least, 3.5) if token in SIGNALS and behind == "selection" else least)
    for text, behind in UI_TEXT:
        check(f"{name}: {text} on {behind}", look[text], look[behind], 4 if (text, behind) == ("editor", "cursor") else 4.5)
    file = f"knurl_{accent}_{mode}"
    body = scopes if file == BASE else f'inherits = "{BASE}"\n'
    (ROOT / "themes" / f"{file}.toml").write_text(HEADER.replace("{name}", name) + "\n" + body + "\n" + palette)
    print(name)
