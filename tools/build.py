#!/usr/bin/env python3
"""Builds light_mode.svg and dark_mode.svg for the profile README.

Usage (from the repo root):
    python tools/build.py

Edit PROFILE below, run the script, commit the two SVGs.
The ASCII art comes from tools/ascii_dark.txt and tools/ascii_light.txt
(50 rows x 80 columns each, one per theme).
today.py then keeps the numbers (age, commits, followers, lines of code) fresh.
"""
import html
import os

# ----------------------------------------------------------------------------
# EDIT ME
# ----------------------------------------------------------------------------
PROFILE = {
    "header": "arthurfleming",  # first line
    # --- system info (set a value to "" to hide that line) ---
    "os": "Windows 10, Ubuntu 26.04",
    "host": "Self-taught student",
    "kernel": "",
    "ide": "VS Code, PyCharm",
    # --- languages ---
    "lang_programming": "R, Python, Go",
    "lang_computer": "",
    "lang_real": "Portuguese, English",
    # --- hobbies ---
    "hobbies": "math, design, programming",
    # --- contact ---
    "email": "flemingsantosa@gmail.com",
    "linkedin": "aflemingsantos",
    "x": "@AFlemingSantos",
    "discord": "",
}
# ----------------------------------------------------------------------------

LINE_W = 58  # characters per line in the right-hand panel (keep in sync with today.py)
LEFT_W = 36  # width of the left half of two-column lines (keep in sync with today.py)
RIGHT_W = LINE_W - LEFT_W - 3
WIDTH, HEIGHT = 985, 560
ASCII_X, ASCII_Y, ASCII_STEP, ASCII_FONT, ASCII_W = 15, 40, 10, 8, 360
PANEL_X, PANEL_Y, PANEL_STEP = 405, 34, 20
ASCII_ROWS = 50

# GitHub palette (Primer): dark = "Dark default", light = "Light default"
THEMES = {
    "dark": dict(bg="#161b22", border="#30363d", art="#c9d1d9", text="#c9d1d9",
                 key="#ffa657", value="#a5d6ff", cc="#616e7f", add="#3fb950",
                 dele="#f85149", header="#c9d1d9"),
    "light": dict(bg="#f6f8fa", border="#d0d7de", art="#24292f", text="#24292f",
                  key="#953800", value="#0a3069", cc="#c2cfde", add="#1a7f37",
                  dele="#cf222e", header="#24292f"),
}


def esc(s):
    return html.escape(s, quote=False)


def leader(n):
    """Dotted filler of exactly n characters, e.g. ' ..... '."""
    if n <= 2:
        return " " * max(n, 1)
    return " " + "." * (n - 2) + " "


def kv(key, value, vid=None):
    """One '. key: ..... value' line. Returns SVG tspans."""
    dots = leader(LINE_W - 2 - len(key) - 1 - len(value))
    did = f' id="{vid}_dots"' if vid else ""
    idv = f' id="{vid}"' if vid else ""
    return (f'<tspan class="cc">. </tspan><tspan class="key">{esc(key)}</tspan>:'
            f'<tspan class="cc"{did}>{dots}</tspan>'
            f'<tspan class="value"{idv}>{esc(value)}</tspan>')


def header(title):
    return f'<tspan class="header">{esc(title)} {"-" * (LINE_W - len(title) - 1)}</tspan>'


def section(title):
    return f'<tspan class="header">- {esc(title)} {"-" * (LINE_W - len(title) - 3)}</tspan>'


def stats_repos_line():
    d1 = leader(LEFT_W - 24 - 1 - 1)
    d2 = leader(RIGHT_W - 6 - 1)
    return ('<tspan class="cc">. </tspan><tspan class="key">Repos</tspan>:'
            f'<tspan class="cc" id="repo_data_dots">{d1}</tspan>'
            '<tspan class="value" id="repo_data">0</tspan> {'
            '<tspan class="key">Contributed</tspan>: <tspan class="value" id="contrib_data">0</tspan>} | '
            '<tspan class="key">Stars</tspan>:'
            f'<tspan class="cc" id="star_data_dots">{d2}</tspan>'
            '<tspan class="value" id="star_data">0</tspan>')


def stats_commits_line():
    d1 = leader(LEFT_W - 10 - 1)
    d2 = leader(RIGHT_W - 10 - 1)
    return ('<tspan class="cc">. </tspan><tspan class="key">Commits</tspan>:'
            f'<tspan class="cc" id="commit_data_dots">{d1}</tspan>'
            '<tspan class="value" id="commit_data">0</tspan> | '
            '<tspan class="key">Followers</tspan>:'
            f'<tspan class="cc" id="follower_data_dots">{d2}</tspan>'
            '<tspan class="value" id="follower_data">0</tspan>')


def stats_loc_line():
    key = "Lines of Code on GitHub"
    d = leader(LINE_W - 2 - len(key) - 1 - len("0 ( 0++, 0-- )"))
    return ('<tspan class="cc">. </tspan><tspan class="key">' + key + '</tspan>:'
            f'<tspan class="cc" id="loc_data_dots">{d}</tspan>'
            '<tspan class="value" id="loc_data">0</tspan> ( '
            '<tspan class="add" id="loc_add">0</tspan>++, '
            '<tspan class="del" id="loc_del">0</tspan>-- )')


def panel_lines():
    p = PROFILE

    def group(rows):
        return [kv(k, p[f], vid) for k, f, vid in rows if p.get(f)]

    out = [header(p["header"])]
    out += group([("OS", "os", None)])
    out.append(kv("Uptime", "0 years, 0 months, 0 days", "age"))
    out += group([("Host", "host", None), ("Kernel", "kernel", None), ("IDE", "ide", None)])
    out.append(None)
    out += group([("Languages.Programming", "lang_programming", None),
                  ("Languages.Computer", "lang_computer", None),
                  ("Languages.Real", "lang_real", None)])
    out.append(None)
    out += group([("Hobbies", "hobbies", None)])
    out.append(None)
    out.append(section("Contact"))
    out += group([("Email", "email", None), ("LinkedIn", "linkedin", None),
                  ("X", "x", None), ("Discord", "discord", None)])
    out.append(None)
    out.append(section("GitHub Stats"))
    out += [stats_repos_line(), stats_commits_line(), stats_loc_line()]
    return out


def build_svg(theme, art_rows):
    c = THEMES[theme]
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" '
        f'viewBox="0 0 {WIDTH} {HEIGHT}" font-family="Consolas, \'DejaVu Sans Mono\', \'Courier New\', monospace">',
        "<style>",
        f'.ascii {{ fill: {c["art"]}; font-size: {ASCII_FONT}px; font-weight: bold; white-space: pre; }}',
        f'.line {{ fill: {c["text"]}; font-size: 16px; white-space: pre; }}',
        f'.key {{ fill: {c["key"]}; font-weight: bold; }}',
        f'.value {{ fill: {c["value"]}; }}',
        f'.cc {{ fill: {c["cc"]}; }}',
        f'.add {{ fill: {c["add"]}; }}',
        f'.del {{ fill: {c["dele"]}; }}',
        f'.header {{ fill: {c["header"]}; font-weight: bold; }}',
        "</style>",
        f'<rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{HEIGHT - 1}" rx="15" '
        f'fill="{c["bg"]}" stroke="{c["border"]}"/>',
    ]
    for i, row in enumerate(art_rows):
        if row.strip():
            # textLength pins every row to the same width, so rows must keep their full 80 characters
            out.append(f'<text x="{ASCII_X}" y="{ASCII_Y + i * ASCII_STEP}" class="ascii" '
                       f'textLength="{ASCII_W}" lengthAdjust="spacingAndGlyphs" '
                       f'xml:space="preserve">{esc(row)}</text>')
    for i, line in enumerate(panel_lines()):
        if line:
            out.append(f'<text x="{PANEL_X}" y="{PANEL_Y + i * PANEL_STEP}" class="line" '
                       f'xml:space="preserve">{line}</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for theme in THEMES:
        with open(os.path.join(root, "tools", f"ascii_{theme}.txt"), encoding="utf-8") as f:
            rows = f.read().split("\n")[:ASCII_ROWS]
        with open(os.path.join(root, f"{theme}_mode.svg"), "w", encoding="utf-8") as f:
            f.write(build_svg(theme, rows))
    print("Wrote dark_mode.svg and light_mode.svg")


if __name__ == "__main__":
    main()
