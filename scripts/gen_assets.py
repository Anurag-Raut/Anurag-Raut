"""Generates every SVG in assets/ for README.md.

Usage: pip install fonttools && python3 scripts/gen_assets.py

Star counts come from the GitHub API at build time. .github/workflows/update-stars.yml
runs this script every 6 hours to keep them current.

Text is drawn as font outlines, so it looks the same on every device. Images named
*-m.svg are the phone versions. The bundled fonts hold only Latin letters, kana and the
kanji in use, plus runes from Noto Sans Runic. For other characters, use the full Zen Kaku
Gothic New from Google Fonts.
"""
import json
import os
from html import escape
from math import cos, pi, sin
from pathlib import Path
from random import Random
from urllib.request import Request, urlopen

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "assets"
BEIGE, SAND, DARK, INK, RED, BLACK = "#dad4bb", "#bab5a1", "#4e4b42", "#2f2c25", "#cd664d", "#1c1915"

# --------------------------------- content ---------------------------------
HEADERS = [("unit", "UNIT DESIGNATION"), ("missions", "CURRENT MISSIONS"), ("log", "MISSION LOG"),
           ("chips", "EQUIPPED PLUG-IN CHIPS"), ("comms", "TRANSMISSION CHANNELS")]
INTRO_LEAD = "Engineer at Fitmedik."
INTRO = "Outside work I build and learn about kernels, bootloaders, AI agents and Android apps, mostly in Rust, Go and C++."
POD_LINES = ["POD 042: Unit online. All systems nominal.", "POD 042: Mission. Run real Android APKs on Linux.",
             "POD 042: Proposal. Learn kernels and bootloaders.", "POD 042: Standing by for transmission."]
UNIT = [("DESIGNATION", "Anurag Raut"), ("AFFILIATION", "Fitmedik"), ("SPECIALTY", "Systems, Android, AI agents"),
        ("PRIMARY LANGUAGES", "Rust · Go · C++"), ("LOCATION", "Mumbai"),
        ("LANGUAGE MODULE · IN PROGRESS", "日本語、ちょっとだけ話せます")]
CHIPS = [("Rust", "LANG"), ("Go", "LANG"), ("C++", "LANG"), ("Neovim", "EDITOR"),
         ("Android", "PLATFORM"), ("React Native", "MOBILE"), ("Linux", "OS")]
PROJECTS = [
    ("acos", "ACOS", "A", "ACOS", "Agent-native Android runtime. Runs stock ART and real APKs in an unprivileged sandbox, so 20+ parallel sessions fit in under 1 GiB instead of ~64 GiB of emulators.", "Rust · Android ART · bwrap"),
    ("gaten", "Gaten", "B", "Gaten", "Tap a bubble, circle some Japanese text, get readings and meanings from an offline dictionary. One-tap Anki cards, optional WaniKani, no account, no server.", "Android · React Native · ML Kit · SQLite"),
    ("tori", "tori", "C", "Tori", "Switch between multiple Claude Code, Codex CLI and Antigravity accounts from your terminal, with live quota bars. On npm as tori-switch.", "Go · Bubble Tea"),
    ("better-redis", "Better-Redis", "D", "Better Redis", "Experimental multithreaded key-value store: sharded keyspace and a hash table that grows one segment at a time instead of rehashing everything.", "C++"),
    ("andb", "ANDB", "E", "ANDB", "Relational, row-oriented SQL database written from scratch, with its own lexer, parser, tree-walking interpreter, B+ tree indexes and ACID transactions.", "C++ · C"),
    ("interfiles", "InterFiles", "F", "InterFiles", "Distributed file system over raw TCP: a master server handles coordination and peer discovery, and peers transfer files directly.", "Go · TCP"),
    ("smtp", "yubin.mail", "G", "SMTP server and client", "SMTP (RFC 5321) implemented from scratch, with STARTTLS and basic authentication.", "Go"),
]


# --------------------------------- drawing ---------------------------------
class Face:
    def __init__(self, key, filename):
        font = TTFont(HERE / "fonts" / filename)
        self.key, self.cmap, self.glyphs = key, font.getBestCmap(), font.getGlyphSet()
        self.upem = font["head"].unitsPerEm


MEDIUM, BLACK_FACE = Face("m", "ZenKakuGothicNew-Medium.ttf"), Face("b", "ZenKakuGothicNew-Black.ttf")
used_glyphs = {}  # glyph id -> outline, collected per SVG and reset by save()


def measure(s, size, face=MEDIUM, spacing=0):
    return sum(face.glyphs[face.cmap[ord(c)]].width for c in s) * size / face.upem + spacing * (len(s) - 1)


def use_glyph(c, face, x, extra=""):
    """Returns a <use> for one character and stores its outline for save()."""
    gid = f"{face.key}{ord(c):x}"
    if gid not in used_glyphs:
        pen = SVGPathPen(face.glyphs, ntos=lambda v: str(round(v)))
        face.glyphs[face.cmap[ord(c)]].draw(pen)
        used_glyphs[gid] = pen.getCommands()
    return f'<use href="#{gid}" x="{round(x)}"{extra}/>'


def text(x, y, s, size, fill, face=MEDIUM, anchor="start", spacing=0):
    """Draws s as outlines. Each glyph is stored once per SVG and reused with <use>."""
    width = measure(s, size, face, spacing)
    x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
    scale, pen_x, uses = size / face.upem, 0, ""
    for c in s:
        glyph = face.glyphs[face.cmap[ord(c)]]
        if c != " ":
            uses += use_glyph(c, face, pen_x)
        pen_x += glyph.width + spacing / scale
    return f'<g fill="{fill}" transform="translate({x:.1f} {y}) scale({scale:.5f} {-scale:.5f})">{uses}</g>'


def wrap(s, width, size, face=MEDIUM):
    """Breaks s on spaces so each line fits width, using the real glyph widths."""
    lines = [""]
    for word in s.split(" "):
        candidate = f"{lines[-1]} {word}".strip()
        if measure(candidate, size, face) <= width:
            lines[-1] = candidate
        else:
            lines.append(word)
    return lines


def save(name, w, h, body, title):
    glyphs = "".join(f'<path id="{gid}" d="{d}"/>' for gid, d in used_glyphs.items())
    used_glyphs.clear()
    (OUT / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}">\n'
        f"<title>{escape(title)}</title>\n<defs>{glyphs}"
        f'<pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="2" height="6" fill="{DARK}" fill-opacity="0.55"/></pattern>'
        f'<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="2" fill="{BEIGE}" fill-opacity="0.05"/></pattern>'
        f"</defs>\n{body}\n</svg>\n")


def rect(x, y, w, h, fill, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w:g}" height="{h}" fill="{fill}" {extra}/>'


def panel(x, y, w, h, shadow=6):
    return rect(x + shadow, y + shadow, w, h, DARK, 'fill-opacity="0.55"') + rect(x, y, w, h, BEIGE)


def dotted(x1, x2, y):
    return f'<path d="M{x1} {y}H{x2}" stroke="{DARK}" stroke-opacity="0.6" stroke-dasharray="2 4"/>'


def arrow(x, y, size, fill):
    return f'<path d="M{x} {y - size}l{size} {size / 2}l{-size} {size / 2}z" fill="{fill}"/>'


def diamond(cx, cy, r):
    return f'<path d="M{cx} {cy - r}l{r} {r}l{-r} {r}l{-r} {-r}z" fill="{BEIGE}"/>'


def tab(label, size, h):
    """Dark tab that is always wide enough for its label."""
    return (rect(0, 0, round(measure(label, size, BLACK_FACE, 3)) + 44, h, DARK)
            + text(20, h / 2 + size * 0.37, label, size, BEIGE, BLACK_FACE, spacing=3))


def pod_log(x, y, size):
    """One Pod 042 line at a time, 4 seconds each, with a block cursor."""
    out = ""
    for i, line in enumerate(POD_LINES):
        cursor = rect(round(x + measure(line, size) + 8), y - size * 0.8, size * 0.5, size * 0.95, BEIGE)
        out += (f'<g opacity="{int(i == 0)}">{text(x, y, line, size, BEIGE)}{cursor}'
                f'<animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;0.02;0.22;0.25;1" dur="16s" begin="{i * 4}s" repeatCount="indefinite"/></g>')
    return out


def title_line(x, y, s, size):
    """Banner title with a short red glitch behind it every 8 seconds."""
    return (f'<g opacity="0">{text(x, y, s, size, RED, BLACK_FACE, spacing=2)}'
            '<animate attributeName="opacity" values="0;0;0.8;0;0.6;0;0" keyTimes="0;0.93;0.94;0.95;0.96;0.97;1" dur="8s" repeatCount="indefinite"/>'
            '<animateTransform attributeName="transform" type="translate" values="0 0;0 0;6 0;0 0;-5 0;0 0;0 0" keyTimes="0;0.93;0.94;0.95;0.96;0.97;1" dur="8s" repeatCount="indefinite"/></g>'
            + text(x, y, s, size, BEIGE, BLACK_FACE, spacing=2))


def frame(w, h, inset, arm):
    a, r, b = inset, w - inset, h - inset
    return (rect(0, 0, w, h, BLACK)
            + f'<g>{rect(0, -8, w, h + 16, "url(#scan)")}<animateTransform attributeName="transform" type="translate" values="0 0;0 4" dur="0.6s" repeatCount="indefinite"/></g>'
            + rect(a, a, w - 2 * a, h - 2 * a, "none", f'stroke="{SAND}" stroke-opacity="0.35"')
            + f'<path d="M{a} {a + arm}V{a}h{arm}M{r - arm} {a}h{arm}v{arm}M{a} {b - arm}v{arm}h{arm}M{r - arm} {b}h{arm}v{-arm}" stroke="{BEIGE}" stroke-width="3" fill="none"/>')


def fetch_stars(repo):
    token = os.environ.get("GITHUB_TOKEN")
    request = Request(f"https://api.github.com/repos/Anurag-Raut/{repo}",
                      headers={"Authorization": f"Bearer {token}"} if token else {})
    with urlopen(request, timeout=20) as response:
        return json.load(response)["stargazers_count"]


def star_tag(x, y, stars, size):
    """Dark tag with a star and the count, for use after a title. y is the title baseline."""
    if not stars:
        return ""
    h, r = size * 1.6, size * 0.55
    top, cx = y - size * 1.4, x + size * 1.05
    points = " ".join(f"{cx + (r if i % 2 == 0 else r * 0.42) * sin(i * pi / 5):.1f},"
                      f"{top + h / 2 - (r if i % 2 == 0 else r * 0.42) * cos(i * pi / 5):.1f}" for i in range(10))
    return (rect(round(x), round(top, 1), size * 2.4 + measure(str(stars), size, BLACK_FACE), round(h, 1), DARK)
            + f'<polygon points="{points}" fill="{BEIGE}"/>'
            + text(x + size * 1.9, round(top + h / 2 + size * 0.36, 1), str(stars), size, BEIGE, BLACK_FACE))


def advance_marker(x, y):
    return (f'<path d="M{x} {y}l10 12l10 -12z" fill="{DARK}"><animate attributeName="opacity" values="1;1;0;0" '
            'keyTimes="0;0.5;0.5;1" dur="1.2s" repeatCount="indefinite"/></path>')


# --------------------------------- banner ---------------------------------
BANNER_ALT = "YoRHa system header: unit Anurag Raut"
body = frame(1200, 320, 16, 30) + rect(48, 40, 1104, 30, BEIGE)
body += text(62, 60, "YoRHa // UNIT SYSTEM", 14, BLACK, BLACK_FACE, spacing=3)
body += text(1118, 60, "BLACK BOX: ONLINE", 14, BLACK, BLACK_FACE, "end", 3) + rect(1127, 50, 10, 10, BLACK)
body += title_line(60, 164, "ANURAG RAUT", 84)
body += text(64, 206, "SYSTEMS / ANDROID / AI AGENTS", 20, SAND, spacing=5)
body += f'<path d="M64 232H1136" stroke="{SAND}" stroke-opacity="0.5"/>' + rect(60, 228, 8, 8, RED)
body += pod_log(64, 270, 20)
body += "".join(rect(1034 + i * 26, 258, 20, 10, BEIGE, 'fill-opacity="0.25"' if i == 3 else "") for i in range(4))
save("banner.svg", 1200, 320, body, BANNER_ALT)

body = frame(400, 250, 8, 18) + rect(20, 20, 360, 26, BEIGE)
body += text(30, 37, "YoRHa // UNIT SYSTEM", 11, BLACK, BLACK_FACE, spacing=2)
body += text(354, 37, "ONLINE", 11, BLACK, BLACK_FACE, "end", 2) + rect(361, 29, 8, 8, BLACK)
body += title_line(28, 102, "ANURAG", 52) + title_line(28, 154, "RAUT", 52)
body += text(30, 184, "SYSTEMS / ANDROID / AI AGENTS", 13, SAND, spacing=2.5)
body += f'<path d="M30 201H370" stroke="{SAND}" stroke-opacity="0.5"/>' + rect(26, 197, 8, 8, RED)
body += pod_log(30, 225, 13)
save("banner-m.svg", 400, 250, body, BANNER_ALT)

# ----------------------------- section headers -----------------------------
for i, (key, label) in enumerate(HEADERS, 1):
    body = panel(0, 0, 1192, 40, 5) + rect(0, 0, 46, 40, DARK) + rect(17, 14, 12, 12, BEIGE)
    body += text(66, 28, label, 22, INK, BLACK_FACE, spacing=4) + rect(790, 11, 170, 18, "url(#hatch)")
    body += text(1168, 26, f"SECTION {i:02d} / {len(HEADERS):02d}", 15, DARK, BLACK_FACE, "end", 3)
    save(f"h-{key}.svg", 1200, 48, body, label)

    body = panel(0, 0, 392, 34, 4) + rect(0, 0, 38, 34, DARK) + rect(14, 12, 10, 10, BEIGE)
    body += text(52, 23, label, 16, INK, BLACK_FACE, spacing=2)
    save(f"h-{key}-m.svg", 400, 40, body, label)

# --------------------------------- intro ---------------------------------
for name, w, size, lead, step, tab_size, tab_h, pad in [("intro.svg", 1200, 21, 26, 34, 14, 34, 36),
                                                       ("intro-m.svg", 400, 16, 19, 25, 11, 30, 18)]:
    lines = wrap(INTRO, w - 10 - 2 * pad - 30, size)
    h = 30 + step * (len(lines) + 1) + 16
    body = tab("UNIT PROFILE", tab_size, tab_h) + panel(0, tab_h, w - 10, h)
    body += text(pad, tab_h + step + 8, INTRO_LEAD, lead, INK, BLACK_FACE)
    for i, line in enumerate(lines):
        body += text(pad, tab_h + step * (i + 2) + 12, line, size, INK)
    body += advance_marker(w - 44, tab_h + h - 24)
    save(name, w, tab_h + h + 8, body, f"{INTRO_LEAD} {INTRO}")

# ------------------------------- unit panel -------------------------------
UNIT_ALT = "Unit data. " + ". ".join(f"{a.capitalize()}: {b}" for a, b in UNIT)
body = tab("UNIT DATA", 14, 34) + panel(0, 34, 1190, 244)
for n, (label, value) in enumerate(UNIT):
    x, y = 40 + (n % 2) * 590, 76 + (n // 2) * 70
    body += text(x, y, label, 14, DARK, BLACK_FACE, spacing=3) + text(x, y + 32, value, 24, INK, BLACK_FACE) + dotted(x, x + 520, y + 45)
save("unit.svg", 1200, 286, body, UNIT_ALT)

body = tab("UNIT DATA", 11, 30) + panel(0, 30, 392, 350, 5)
for n, (label, value) in enumerate(UNIT):
    y = 58 + n * 56
    body += text(18, y, label, 11, DARK, BLACK_FACE, spacing=2) + text(18, y + 25, value, 19, INK, BLACK_FACE) + dotted(18, 374, y + 35)
save("unit-m.svg", 400, 388, body, UNIT_ALT)

# ------------------------------ project cards ------------------------------
for key, repo, letter, name, desc, stack in PROJECTS:
    stars = fetch_stars(repo)
    alt = f"Record {letter}: {name}. {desc} Stack: {stack}."
    lines = wrap(desc, 710, 19)
    assert len(lines) <= 3, f"{name}: description needs {len(lines)} lines, the desktop card fits 3"
    body = panel(0, 0, 1190, 160) + rect(0, 0, 92, 160, DARK)
    body += text(46, 32, "RECORD", 12, SAND, BLACK_FACE, "middle", 2) + text(46, 112, letter, 68, BEIGE, BLACK_FACE, "middle")
    body += text(118, 44, name, 30, INK, BLACK_FACE) + star_tag(118 + measure(name, 30, BLACK_FACE) + 18, 44, stars, 17) + dotted(118, 830, 60)
    body += "".join(text(118, 88 + i * 25, line, 19, INK) for i, line in enumerate(lines))
    body += f'<path d="M850 18V142" stroke="{DARK}" stroke-opacity="0.5"/>' + text(874, 38, "STACK", 14, DARK, BLACK_FACE, spacing=3)
    for i, item in enumerate(stack.split(" · ")):
        body += arrow(874, 65 + i * 24, 9, DARK) + text(892, 66 + i * 24, item, 18, INK, BLACK_FACE)
    body += text(1150, 38, "OPEN", 14, DARK, BLACK_FACE, "end", 2) + arrow(1158, 38, 10, DARK)
    save(f"card-{key}.svg", 1200, 170, body, alt)

    lines, stack_lines = wrap(desc, 356, 14.5), wrap(stack, 356, 14, BLACK_FACE)
    stack_y = 98 + len(lines) * 21 + 8
    h = stack_y + 22 + len(stack_lines) * 19
    body = panel(0, 0, 392, h, 5) + rect(0, 0, 392, 30, DARK)
    body += text(16, 20, f"RECORD {letter}", 12, BEIGE, BLACK_FACE, spacing=3)
    body += text(362, 20, "OPEN", 12, SAND, BLACK_FACE, "end", 2) + arrow(368, 20, 9, SAND)
    body += text(16, 62, name, 25, INK, BLACK_FACE) + star_tag(16 + measure(name, 25, BLACK_FACE) + 14, 62, stars, 14) + dotted(16, 376, 75)
    body += "".join(text(16, 98 + i * 21, line, 14.5, INK) for i, line in enumerate(lines))
    body += text(16, stack_y, "STACK", 11, DARK, BLACK_FACE, spacing=2)
    body += "".join(text(16, stack_y + 20 + i * 19, line, 14, INK, BLACK_FACE) for i, line in enumerate(stack_lines))
    save(f"card-{key}-m.svg", 400, h + 10, body, alt)

# ------------------------------ plug-in chips ------------------------------
CHIPS_ALT = "Equipped plug-in chips: " + ", ".join(n for n, _ in CHIPS)
for name, w, cols, step_x, step_y, cw, ch, size in [("chips.svg", 1200, 4, 302, 64, 282, 46, 19), ("chips-m.svg", 400, 2, 200, 52, 188, 40, 16)]:
    body = ""
    for n in range(8):
        x, y = (n % cols) * step_x, (n // cols) * step_y
        mid = y + ch / 2 + size * 0.37
        if n < len(CHIPS):
            body += panel(x, y, cw, ch, 5) + rect(x, y, ch, ch, DARK) + diamond(x + ch / 2, y + ch / 2, 8)
            body += text(x + ch + 13, mid, CHIPS[n][0], size, INK, BLACK_FACE)
            if cols == 4:
                body += text(x + cw - 13, y + 28, CHIPS[n][1], 13, DARK, BLACK_FACE, "end", 1.5)
        else:
            body += rect(x, y, cw, ch, "none", f'stroke="{SAND}" stroke-opacity="0.5" stroke-dasharray="4 4"')
            body += text(x + cw / 2, mid - 1, "EMPTY SLOT", size - 5, SAND, MEDIUM, "middle", 3)
    save(name, w, (7 // cols) * step_y + ch + 8, body, CHIPS_ALT)

# --------------------------- closing A2 dialogue ---------------------------
RUNIC = Face("r", "NotoSansRunic-Regular.ttf")
LOOP, ENGLISH = 13, 7.5  # seconds: full cycle, and how long each letter stays readable
NOISE_COUNT = 6  # wrong characters each letter flips through
WIDE_NOISE = [(c, RUNIC) for c in "ᚠᚢᚦᚨᚱᚷᚹᚺᛃᛇᛈᛉᛏᛒᛖᛗᛞᛟᛠᛣ"] + [(c, BLACK_FACE) for c in "世界美命終生死人心光空あえきぬのまゆるアカネホヌ"]
THIN_NOISE = [(c, RUNIC) for c in "ᛁᛌᛍᛧ"] + [(c, BLACK_FACE) for c in "1!|:"]


def scrambled_text(x, y, s, size, fill, face, rng, start):
    """Draws s so it loops: runes and Japanese, English resolving left to right, then scrambled again.

    Every letter has a stack of noise characters flipping quickly, and swaps with the real
    letter once per LOOP. start is the second the first letter resolves. Noise is squeezed
    into the letter's width, so nothing shifts. rng must be seeded: unchanged input has to
    give an identical file, or the daily Action would commit every day.
    """
    scale, pen_x, uses = size / face.upem, 0, ""
    for i, c in enumerate(s):
        cell = face.glyphs[face.cmap[ord(c)]].width
        if c != " ":
            delay = start + i * LETTER_STEP + rng.random() * 0.3 - LOOP
            flip = rng.choice([0.9, 1.2, 1.5])
            noise = ""
            for k, (char, noise_face) in enumerate(rng.sample(WIDE_NOISE if cell > face.upem * 0.4 else THIN_NOISE, NOISE_COUNT)):
                width = noise_face.glyphs[noise_face.cmap[ord(char)]].width
                squeeze = min(1, cell / width)
                offset = pen_x + (cell - width * squeeze) / 2
                weight = ' stroke-width="45"' if noise_face is RUNIC else ""
                noise += use_glyph(char, noise_face, 0, f'{weight} transform="translate({offset:.0f} 0) scale({squeeze:.2f} 1)" style="animation-duration:{flip}s;animation-delay:{-flip * k / NOISE_COUNT:.2f}s"')
            uses += use_glyph(c, face, pen_x, f' class="e" style="animation-delay:{delay:.2f}s"')
            uses += f'<g class="n" style="animation-delay:{delay:.2f}s">{noise}</g>'
        pen_x += cell
    return f'<g fill="{fill}" stroke="{fill}" stroke-width="0" transform="translate({x:.1f} {y}) scale({scale:.5f} {-scale:.5f})">{uses}</g>'


LETTER_STEP = 0.05  # seconds between one letter resolving and the next
hold, flip_end = 100 * ENGLISH / LOOP, 100 / NOISE_COUNT - 0.1
# Without animation (reduced motion), the noise is invisible and the English text shows.
SCRAMBLE_CSS = (
    f"<style>.e,.n{{animation:e {LOOP}s step-end infinite}}.n{{opacity:0;animation-name:n}}.n use{{animation:f 1s step-end infinite}}"
    f"@keyframes e{{0%{{opacity:1}}{hold:.2f}%,to{{opacity:0}}}}@keyframes n{{0%{{opacity:0}}{hold:.2f}%,to{{opacity:1}}}}"
    f"@keyframes f{{0%{{visibility:visible}}{flip_end:.2f}%,to{{visibility:hidden}}}}"
    "@media(prefers-reduced-motion:reduce){.e,.n,.n use{animation:none}}</style>")

QUOTE = ["I never quite realized...", "how beautiful this world is."]
CREDIT = "NieR: Automata // meaningless [C]ode"
for name, w, lines, size, step, tab_size, tab_h, pad, credit in [
        ("quote.svg", 1200, [" ".join(QUOTE)], 32, 0, 14, 34, 36, 15), ("quote-m.svg", 400, QUOTE, 23, 32, 11, 30, 18, 11)]:
    first = tab_h + size + 22
    rule = first + step * (len(lines) - 1) + 22
    h = rule + credit + 32 - tab_h
    body = tab("A2", tab_size, tab_h) + panel(0, tab_h, w - 10, h)
    body += SCRAMBLE_CSS + "".join(scrambled_text(pad, first + i * step, line, size, INK, BLACK_FACE, Random(i), 1.5 + i * len(lines[0]) * LETTER_STEP)
                                   for i, line in enumerate(lines))
    body += dotted(pad, w - 10 - pad, rule) + text(pad, rule + credit + 11, CREDIT, credit, DARK, BLACK_FACE, spacing=1.5)
    # README.md links this panel to the music, so it needs a visible cue.
    play_x, play_y = w - 76, rule + credit + 11
    body += text(play_x, play_y, "PLAY", credit, DARK, BLACK_FACE, "end", 2) + arrow(play_x + 6, play_y, credit * 0.75, DARK)
    body += advance_marker(w - 44, tab_h + h - 24)
    save(name, w, tab_h + h + 8, body, " ".join(QUOTE) + " A2, NieR: Automata")
