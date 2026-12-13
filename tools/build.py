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
import re

# ----------------------------------------------------------------------------
# EDIT ME
# Same lines as the reference card. A "" value hides that line.
# ----------------------------------------------------------------------------
PROFILE = {
    "header": "arthurfleming",
    "os": "Windows 10",
    "host": "Self-taught student",
    "kernel": "None",
    "ide": "VS Code, PyCharm",
    "lang_programming": "Python, PowerShell",
    "lang_computer": "None",
    "lang_real": "Portuguese, English",
    "hobbies_software": "Data, Design, Programming",
    "hobbies_hardware": "Raspberry Pi, Arduino",
    "email_personal": "flemingsantosa@gmail.com",
    "email_personal_2": "arthurflemingsantos124@gmail.com",
    "email_work": "artfleming.santos@outlook.com",
    "linkedin": "aflemingsantos",
    "x": "@AFlemingSantos",
}
# ----------------------------------------------------------------------------

LINE_W = 58  # characters per line in the right-hand panel (keep in sync with today.py)
LEFT_W = 36  # width of the left half of two-column lines (keep in sync with today.py)
RIGHT_W = LINE_W - LEFT_W - 3
WIDTH, HEIGHT = 985, 560
ASCII_X, ASCII_Y, ASCII_STEP, ASCII_FONT, ASCII_W = 15, 40, 10, 8, 360
PANEL_X, PANEL_Y, PANEL_STEP = 405, 34, 20
ASCII_ROWS = 50

# Syntax palette (dark from the swatch; light uses the same hues, darkened).
# key = keywords, value = strings, cc = comments, add = numbers, del = escapes,
# header = functions, art/text = foreground.
THEMES = {
    "dark": dict(bg="#1c1c1e", border="#2e2e32", art="#c4c4c7", text="#c4c4c7",
                 key="#c6abd6", value="#b4c8a2", cc="#8e8e90", add="#d7b299",
                 dele="#dcadac", header="#f4f4f5"),
    "light": dict(bg="#f4f4f5", border="#d0d0d3", art="#3f3f42", text="#3f3f42",
                 key="#7a5a8a", value="#5a7a4a", cc="#8e8e90", add="#9a6a4a",
                 dele="#a07070", header="#1c1c1e"),
}


def esc(s):
    return html.escape(s, quote=False)


def leader(n):
    """Dotted filler of exactly n characters, e.g. ' ..... '."""
    if n <= 2:
        return " " * max(n, 1)
    return " " + "." * (n - 2) + " "


def key_spans(key):
    """'Languages.Programming' -> two key tspans joined by a dot, as in the reference card."""
    return ".".join(f'<tspan class="key">{esc(part)}</tspan>' for part in key.split("."))


def kv(key, value, vid=None):
    """One '. key: ..... value' line. Returns SVG tspans."""
    dots = leader(LINE_W - 2 - len(key) - 1 - len(value))
    did = f' id="{vid}_dots"' if vid else ""
    idv = f' id="{vid}"' if vid else ""
    return (f'<tspan class="cc">. </tspan>{key_spans(key)}:'
            f'<tspan class="cc"{did}>{dots}</tspan>'
            f'<tspan class="value"{idv}>{esc(value)}</tspan>')


def blank():
    return '<tspan class="cc">. </tspan>'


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


def panel_lines(age):
    p = PROFILE

    def group(rows):
        return [kv(k, p[f], vid) for k, f, vid in rows if p.get(f)]

    out = [header(p["header"])]
    out += group([("OS", "os", None)])
    out.append(kv("Uptime", age, "age"))
    out += group([("Host", "host", None), ("Kernel", "kernel", None), ("IDE", "ide", None)])
    out.append(blank())
    out += group([("Languages.Programming", "lang_programming", None),
                  ("Languages.Computer", "lang_computer", None),
                  ("Languages.Real", "lang_real", None)])
    out.append(blank())
    out += group([("Hobbies.Software", "hobbies_software", None),
                  ("Hobbies.Hardware", "hobbies_hardware", None)])
    out.append(None)
    out.append(section("Contact"))
    out += group([("Email.Personal", "email_personal", None),
                  ("Email.Personal", "email_personal_2", None),
                  ("Email.Work", "email_work", None),
                  ("LinkedIn", "linkedin", None),
                  ("X", "x", None)])
    out.append(None)
    out.append(section("GitHub Stats"))
    out += [stats_repos_line(), stats_commits_line(), stats_loc_line()]
    return out


def existing_age(root):
    path = os.path.join(root, "light_mode.svg")
    if not os.path.exists(path):
        return "0 years, 0 months, 0 days"
    match = re.search(r'id="age">(.*?)</tspan>', open(path, encoding="utf-8").read())
    return match.group(1) if match else "0 years, 0 months, 0 days"


def build_svg(theme, art_rows, age):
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
    for i, line in enumerate(panel_lines(age)):
        if line:
            out.append(f'<text x="{PANEL_X}" y="{PANEL_Y + i * PANEL_STEP}" class="line" '
                       f'xml:space="preserve">{line}</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    age = existing_age(root)
    for theme in THEMES:
        with open(os.path.join(root, "tools", f"ascii_{theme}.txt"), encoding="utf-8") as f:
            rows = f.read().split("\n")[:ASCII_ROWS]
        with open(os.path.join(root, f"{theme}_mode.svg"), "w", encoding="utf-8") as f:
            f.write(build_svg(theme, rows, age))
    print("Wrote dark_mode.svg and light_mode.svg")


if __name__ == "__main__":
    main()
