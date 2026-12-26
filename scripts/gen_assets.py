"""Generates the SVG assets used by README.md. Usage: python3 scripts/gen_assets.py assets"""
import sys
import textwrap
from html import escape

OUT = sys.argv[1]
BEIGE, SAND, DARK, INK, RED, BLACK = "#dad4bb", "#bab5a1", "#4e4b42", "#2f2c25", "#cd664d", "#1c1915"
SERIF = "'Bodoni Moda','Didot','Bodoni 72','Playfair Display','Times New Roman',serif"
MONO = "'Courier New',Courier,'DejaVu Sans Mono',monospace"

HATCH = f"""<pattern id="h" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="2" height="6" fill="{DARK}" fill-opacity="0.55"/></pattern>"""


def svg(name, w, h, body, title):
    with open(f"{OUT}/{name}", "w") as f:
        f.write(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}">\n'
            f"<title>{escape(title)}</title>\n<defs>{HATCH}</defs>\n{body}\n</svg>\n"
        )


def panel(x, y, w, h, fill=BEIGE, shadow=6):
    return (
        f'<rect x="{x+shadow}" y="{y+shadow}" width="{w}" height="{h}" fill="{DARK}" fill-opacity="0.55"/>'
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>'
    )


def text(x, y, s, size, fill, family=MONO, weight=400, anchor="start", spacing=0):
    return (
        f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
        f'fill="{fill}" text-anchor="{anchor}" letter-spacing="{spacing}">{escape(s)}</text>'
    )


# ---- section headers ----
headers = [("unit", "UNIT DESIGNATION"), ("missions", "CURRENT MISSIONS"), ("log", "MISSION LOG"),
           ("chips", "EQUIPPED PLUG-IN CHIPS"), ("comms", "TRANSMISSION CHANNELS")]
for i, (key, label) in enumerate(headers, 1):
    body = (
        panel(0, 0, 1192, 38, shadow=5)
        + f'<rect width="46" height="38" fill="{DARK}"/><rect x="17" y="13" width="12" height="12" fill="{BEIGE}"/>'
        + text(68, 27, label, 22, INK, SERIF, 800, spacing=4)
        + '<rect x="790" y="10" width="170" height="18" fill="url(#h)"/>'
        + text(1168, 25, f"SECTION {i:02d} / {len(headers):02d}", 14, DARK, weight=700, anchor="end", spacing=3)
    )
    svg(f"h-{key}.svg", 1200, 46, body, label)

# ---- unit status panel ----
cells = [("DESIGNATION", "Anurag Raut"), ("AFFILIATION", "Fitmedik"), ("SPECIALTY", "Systems, Android, AI agents"),
         ("PRIMARY LANGUAGES", "Rust · Go · C++"), ("LOCATION", "Mumbai"),
         ("LANGUAGE MODULE · IN PROGRESS", "日本語、ちょっとだけ話せます")]
body = f'<rect width="260" height="34" fill="{DARK}"/>' + text(20, 22, "UNIT DATA", 13, BEIGE, weight=700, spacing=4)
body += panel(0, 34, 1190, 234)
for n, (label, value) in enumerate(cells):
    x, y = 40 + (n % 2) * 590, 76 + (n // 2) * 66
    body += text(x, y, label, 14, DARK, weight=700, spacing=3)
    body += text(x, y + 29, value, 24, INK, SERIF, 700)
    body += f'<path d="M{x} {y+40}H{x+520}" stroke="{DARK}" stroke-opacity="0.6" stroke-dasharray="2 4"/>'
svg("unit.svg", 1200, 276, body, "Unit data: " + "; ".join(f"{a}: {b}" for a, b in cells))

# ---- plug-in chips (8 slots, last one empty) ----
chips = [("Rust", "LANG"), ("Go", "LANG"), ("C++", "LANG"), ("Neovim", "EDITOR"),
         ("Android", "PLATFORM"), ("React Native", "MOBILE"), ("Linux", "OS")]
body = ""
for n in range(8):
    x, y = (n % 4) * 302, (n // 4) * 62
    if n < len(chips):
        name, kind = chips[n]
        body += panel(x, y, 282, 44, shadow=5)
        body += f'<rect x="{x}" y="{y}" width="44" height="44" fill="{DARK}"/>'
        body += f'<path d="M{x+22} {y+14}l8 8l-8 8l-8 -8z" fill="{BEIGE}"/>'
        body += text(x + 58, y + 28, name, 18, INK, weight=700)
        body += text(x + 268, y + 27, kind, 12, DARK, weight=700, anchor="end", spacing=2)
    else:
        body += f'<rect x="{x}" y="{y}" width="282" height="44" fill="none" stroke="{SAND}" stroke-opacity="0.5" stroke-dasharray="4 4"/>'
        body += text(x + 141, y + 28, "EMPTY SLOT", 13, SAND, anchor="middle", spacing=3).replace("<text", '<text fill-opacity="0.6"')
svg("chips.svg", 1200, 116, body, "Equipped plug-in chips: " + ", ".join(n for n, _ in chips))

# ---- project cards ----
projects = [
    ("acos", "A", "ACOS", "Agent-native Android runtime. Runs stock ART and real APKs in an unprivileged sandbox, so 20+ parallel sessions fit in under 1 GiB instead of ~64 GiB of emulators.", "Rust · Android ART · bwrap", "github.com/Anurag-Raut/ACOS"),
    ("gaten", "B", "Gaten", "Tap a bubble, circle some Japanese text, get readings and meanings from an offline dictionary. One-tap Anki cards, optional WaniKani, no account, no server.", "Android · React Native · ML Kit · SQLite", "github.com/Anurag-Raut/Gaten"),
    ("tori", "C", "Tori", "Switch between multiple Claude Code, Codex CLI and Antigravity accounts from your terminal, with live quota bars. On npm as tori-switch.", "Go · Bubble Tea", "github.com/Anurag-Raut/tori"),
    ("better-redis", "D", "Better Redis", "Experimental multithreaded key-value store: sharded keyspace and a hash table that grows one segment at a time instead of rehashing everything.", "C++", "github.com/Anurag-Raut/Better-Redis"),
    ("andb", "E", "ANDB", "Relational, row-oriented SQL database written from scratch, with its own lexer, parser, tree-walking interpreter, B+ tree indexes and ACID transactions.", "C++ · C", "github.com/Anurag-Raut/ANDB"),
    ("interfiles", "F", "InterFiles", "Distributed file system over raw TCP: a master server handles coordination and peer discovery, and peers transfer files directly.", "Go · TCP", "github.com/Anurag-Raut/InterFiles"),
    ("smtp", "G", "SMTP server and client", "SMTP (RFC 5321) implemented from scratch, with STARTTLS and basic authentication.", "Go", "github.com/Anurag-Raut/yubin.mail"),
]
for key, letter, name, desc, stack, url in projects:
    body = panel(0, 0, 1190, 132)
    body += f'<rect width="92" height="132" fill="{DARK}"/>'
    body += text(46, 26, "RECORD", 11, SAND, weight=700, anchor="middle", spacing=3)
    body += text(46, 92, letter, 64, BEIGE, SERIF, 800, anchor="middle")
    body += text(118, 44, name, 30, INK, SERIF, 800)
    body += f'<path d="M118 58H830" stroke="{DARK}" stroke-opacity="0.6" stroke-dasharray="2 4"/>'
    for i, line in enumerate(textwrap.wrap(desc, 66)):
        body += text(118, 82 + i * 22, line, 17, INK)
    body += f'<path d="M850 16V116" stroke="{DARK}" stroke-opacity="0.5"/>'
    body += text(874, 42, "STACK", 13, DARK, weight=700, spacing=3)
    for i, item in enumerate(stack.split(" · ")):
        body += text(874, 64 + i * 20, "▸ " + item, 16, INK, weight=700)
    body += text(1166, 22, "OPEN ▸", 13, DARK, weight=700, anchor="end", spacing=2)
    svg(f"card-{key}.svg", 1200, 140, body, f"Record {letter}: {name}. {desc} Stack: {stack}.")

# ---- footer subtitle bar ----
body = (
    f'<rect x="1" y="1" width="1198" height="98" fill="{BLACK}" stroke="{SAND}" stroke-opacity="0.45"/>'
    f'<g stroke="{BEIGE}" stroke-width="3" fill="none"><path d="M1 22V1h21"/><path d="M1178 1h21v21"/><path d="M1 78v21h21"/><path d="M1178 99h21V78"/></g>'
    + text(600, 44, "A FUTURE IS NOT GIVEN TO YOU.", 20, BEIGE, SERIF, 700, anchor="middle", spacing=4)
    + text(600, 74, "IT IS SOMETHING YOU MUST TAKE FOR YOURSELF.", 20, BEIGE, SERIF, 700, anchor="middle", spacing=4)
)
svg("footer.svg", 1200, 100, body, "A future is not given to you. It is something you must take for yourself.")

# ---- intro dialogue box ----
lines = ["Engineer at Fitmedik. Outside work I build and learn about kernels, bootloaders,",
         "AI agents and Android apps, mostly in Rust, Go and C++."]
body = f'<rect width="300" height="34" fill="{DARK}"/>' + text(20, 22, "UNIT PROFILE // TRANSMISSION", 13, BEIGE, weight=700, spacing=3)
body += panel(0, 34, 1190, 116)
for i, line in enumerate(lines):
    body += text(595, 88 + i * 34, line, 21, INK, anchor="middle", weight=700 if i == 0 else 400)
body += f'<path d="M1150 122l10 12l10 -12z" fill="{DARK}"><animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1.2s" repeatCount="indefinite"/></path>'
svg("intro.svg", 1200, 160, body, " ".join(lines))


# =================== MOBILE VARIANTS (viewBox 400 wide, served via <picture> max-width:600px) ===================
def lines_for(s, width):
    return textwrap.wrap(s, width)


# banner
pods = ["POD 042: UNIT ONLINE. ALL SYSTEMS NOMINAL.", "POD 042: RUN REAL ANDROID APKS ON LINUX.",
        "POD 042: LEARN KERNELS, BOOTLOADERS, AGENTS.", "POD 042: STANDING BY FOR TRANSMISSION."]
body = f'<rect width="400" height="250" fill="{BLACK}"/>'
body += f'<rect x="8" y="8" width="384" height="234" fill="none" stroke="{SAND}" stroke-opacity="0.35"/>'
body += f'<g stroke="{BEIGE}" stroke-width="3" fill="none"><path d="M8 26V8h18"/><path d="M374 8h18v18"/><path d="M8 224v18h18"/><path d="M374 242h18v-18"/></g>'
body += f'<rect x="20" y="20" width="360" height="24" fill="{BEIGE}"/>'
body += text(30, 36, "YoRHa // UNIT SYSTEM", 11, BLACK, weight=700, spacing=2)
body += text(370, 36, "ONLINE ■", 11, BLACK, weight=700, anchor="end", spacing=2)
body += text(28, 104, "ANURAG", 52, BEIGE, SERIF, 900, spacing=1)
body += text(28, 154, "RAUT", 52, BEIGE, SERIF, 900, spacing=1)
body += text(30, 182, "ENGINEER · FITMEDIK", 13, SAND, spacing=3)
body += text(30, 200, "SYSTEMS / ANDROID / AGENTS", 13, SAND, spacing=3)
body += f'<path d="M30 212H370" stroke="{SAND}" stroke-opacity="0.5"/><rect x="26" y="208" width="8" height="8" fill="{RED}"/>'
for i, p in enumerate(pods):
    body += (f'<text x="30" y="232" font-family="{MONO}" font-size="12" fill="{BEIGE}" opacity="{1 if i == 0 else 0}">{escape(p)} ▮'
             f'<animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;0.02;0.22;0.25;1" dur="16s" begin="{i*4}s" repeatCount="indefinite"/></text>')
svg("banner-m.svg", 400, 250, body, "YoRHa system header: unit Anurag Raut, engineer at Fitmedik.")

# section headers
for key, label in headers:
    body = (panel(0, 0, 392, 32, shadow=4)
            + f'<rect width="38" height="32" fill="{DARK}"/><rect x="14" y="10" width="11" height="11" fill="{BEIGE}"/>'
            + text(52, 22, label, 16, INK, SERIF, 800, spacing=2))
    svg(f"h-{key}-m.svg", 400, 40, body, label)

# intro dialogue
intro_text = " ".join(lines)
wrapped = lines_for(intro_text, 34)
h = 34 + 24 + len(wrapped) * 24 + 22
body = f'<rect width="250" height="30" fill="{DARK}"/>' + text(14, 20, "UNIT PROFILE // TRANSMISSION", 10, BEIGE, weight=700, spacing=1)
body += panel(0, 30, 392, h - 36)
for i, line in enumerate(wrapped):
    body += text(18, 62 + i * 24, line, 15, INK, weight=700 if i < 1 else 400)
body += f'<path d="M366 {h-22}l8 10l8 -10z" fill="{DARK}"><animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1.2s" repeatCount="indefinite"/></path>'
svg("intro-m.svg", 400, h, body, intro_text)

# unit panel (single column)
body = f'<rect width="150" height="30" fill="{DARK}"/>' + text(14, 20, "UNIT DATA", 11, BEIGE, weight=700, spacing=3)
body += panel(0, 30, 392, 6 * 54 + 22)
for n, (label, value) in enumerate(cells):
    y = 62 + n * 54
    body += text(18, y, label.replace(" · IN PROGRESS", " · WIP"), 11, DARK, weight=700, spacing=2)
    body += text(18, y + 24, value, 19, INK, SERIF, 700)
    body += f'<path d="M18 {y+33}H374" stroke="{DARK}" stroke-opacity="0.6" stroke-dasharray="2 4"/>'
svg("unit-m.svg", 400, 30 + 6 * 54 + 22 + 6, body, "Unit data: " + "; ".join(f"{a}: {b}" for a, b in cells))

# cards
for key, letter, name, desc, stack, url in projects:
    dl = lines_for(desc, 46)
    sl = lines_for("STACK: " + stack, 40)
    y0 = 74
    h = y0 + 22 + len(dl) * 19 + 10 + len(sl) * 18 + 14
    body = panel(0, 0, 392, h - 6, shadow=5)
    body += f'<rect width="392" height="28" fill="{DARK}"/>'
    body += text(12, 19, f"RECORD {letter}", 12, BEIGE, weight=700, spacing=3)
    body += text(380, 19, "OPEN ▸", 12, SAND, weight=700, anchor="end", spacing=2)
    body += text(16, 60, name, 25, INK, SERIF, 800)
    body += f'<path d="M16 72H376" stroke="{DARK}" stroke-opacity="0.6" stroke-dasharray="2 4"/>'
    for i, line in enumerate(dl):
        body += text(16, y0 + 22 + i * 19, line, 13, INK)
    sy = y0 + 22 + len(dl) * 19 + 10
    for i, line in enumerate(sl):
        body += text(16, sy + 4 + i * 18, line, 13, INK, weight=700)
    svg(f"card-{key}-m.svg", 400, h, body, f"Record {letter}: {name}. {desc} Stack: {stack}.")

# chips (2 columns, no category tag)
body = ""
for n in range(8):
    x, y = (n % 2) * 198, (n // 2) * 50
    if n < len(chips):
        name = chips[n][0]
        body += panel(x, y, 186, 38, shadow=4)
        body += f'<rect x="{x}" y="{y}" width="38" height="38" fill="{DARK}"/><path d="M{x+19} {y+11}l8 8l-8 8l-8 -8z" fill="{BEIGE}"/>'
        body += text(x + 50, y + 24, name, 15, INK, weight=700)
    else:
        body += f'<rect x="{x}" y="{y}" width="186" height="38" fill="none" stroke="{SAND}" stroke-opacity="0.5" stroke-dasharray="4 4"/>'
        body += text(x + 93, y + 24, "EMPTY SLOT", 12, SAND, anchor="middle", spacing=2).replace("<text", '<text fill-opacity="0.6"')
svg("chips-m.svg", 400, 4 * 50 + 4, body, "Equipped plug-in chips: " + ", ".join(n for n, _ in chips))

# footer
fl = ["A FUTURE IS NOT GIVEN TO YOU.", "IT IS SOMETHING YOU", "MUST TAKE FOR YOURSELF."]
body = (f'<rect x="1" y="1" width="398" height="118" fill="{BLACK}" stroke="{SAND}" stroke-opacity="0.45"/>'
        f'<g stroke="{BEIGE}" stroke-width="3" fill="none"><path d="M1 20V1h19"/><path d="M380 1h19v19"/><path d="M1 100v19h19"/><path d="M380 119h19v-19"/></g>')
for i, line in enumerate(fl):
    body += text(200, 44 + i * 26, line, 14, BEIGE, SERIF, 700, anchor="middle", spacing=2)
svg("footer-m.svg", 400, 120, body, "A future is not given to you. It is something you must take for yourself.")
