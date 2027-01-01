"""Generate every original SVG figure used by the portfolio.

Run:  python tools/art.py                      write assets/svg/<name>.svg
      python tools/art.py --export DIR         also write standalone copies into DIR

assets/svg/<name>.svg is transparent and is inlined into index.html by build.py.
The exported copies carry their own background so they can be used on their own.

All drawings are concept visualizations. Values, addresses, state names and
waveforms are illustrative and are not copied from any lab record, team file
or challenge file.
"""
import html
import math
import pathlib
import random
import sys

SITE = pathlib.Path(__file__).resolve().parent.parent
OUT = SITE / "assets" / "svg"
EXPORT = pathlib.Path(sys.argv[sys.argv.index("--export") + 1]).resolve() if "--export" in sys.argv else None

MONO = "'IBM Plex Mono', ui-monospace, 'Cascadia Mono', Consolas, monospace"
SERIF = "Newsreader, 'Iowan Old Style', 'Palatino Linotype', Georgia, serif"

# Light figures sit on ivory cards, dark figures sit on slate bands.
L = dict(bg="#FBF9F3", ink="#18222B", mute="#56626C", line="#C9C2B2", soft="#E6E0D1",
         teal="#0E6F6B", teal2="#1A8F88", wash="#D9E8E3", amber="#96590A",
         amberw="#F3E3C3", red="#A63D2F", redw="#F2D9D2")
D = dict(bg="#1E2D38", panel="#16222B", ink="#EDE8DB", mute="#9FB0BA", line="#3A4C59",
         soft="#28394A", teal="#5EC4B8", teal2="#2E8F88", wash="#1D3A3F",
         amber="#E2B25C", red="#E3806E", deep="#0E161C")
LAMP = dict(r="#E0564A", y="#F0B93A", g="#3FCF8E", off="#2A3A46")


def a(**kw):
    """Attributes from keywords: font_size -> font-size, class_ -> class."""
    out = []
    for k, v in kw.items():
        if v is None:
            continue
        out.append(f' {k.rstrip("_").replace("_", "-")}="{v}"')
    return "".join(out)


def t(x, y, s, size=11, fill=None, anchor=None, **kw):
    return f"<text{a(x=x, y=y, font_size=size, fill=fill, text_anchor=anchor, **kw)}>{html.escape(str(s))}</text>"


def rect(x, y, w, h, **kw):
    return f"<rect{a(x=x, y=y, width=w, height=h, **kw)}/>"


def circ(cx, cy, r, **kw):
    return f"<circle{a(cx=cx, cy=cy, r=r, **kw)}/>"


def path(d, **kw):
    kw.setdefault("fill", "none")
    return f"<path{a(d=d, **kw)}/>"


def line(x1, y1, x2, y2, **kw):
    return f"<line{a(x1=x1, y1=y1, x2=x2, y2=y2, **kw)}/>"


def g(content, **kw):
    return f"<g{a(**kw)}>{''.join(content) if isinstance(content, list) else content}</g>"


def arrow_marker(mid, color):
    return (f'<marker id="{mid}" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="7" '
            f'markerHeight="7" orient="auto-start-reverse"><path d="M1,1 L9,5 L1,9 Z" fill="{color}"/></marker>')


def n(v):
    """Short number formatting for path data."""
    return f"{v:.1f}".rstrip("0").rstrip(".")


def save(name, w, h, body, title, desc, pal, linked=False):
    body = "".join(body) if isinstance(body, list) else body
    head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'class="art art-{name}" font-family="{MONO}" ')
    if linked:
        head += f'role="group" aria-label="{html.escape(title)}">'
        meta = ""
    else:
        head += f'role="img" aria-labelledby="{name}-t {name}-d">'
        meta = f'<title id="{name}-t">{html.escape(title)}</title><desc id="{name}-d">{html.escape(desc)}</desc>'
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{name}.svg").write_text(head + meta + body + "</svg>\n", encoding="utf-8")
    if EXPORT is None:
        return
    EXPORT.mkdir(parents=True, exist_ok=True)
    bg = rect(0, 0, w, h, fill=pal["bg"])
    (EXPORT / f"{name}.svg").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n' + head + meta + bg + body + "</svg>\n", encoding="utf-8")


# ---------------------------------------------------------------- hero index
PROJECTS = [
    ("01", "Narrative reviewer"), ("02", "Agent security lab"), ("03", "Finance Desk"),
    ("04", "FPGA controller"), ("05", "Password analyzer"), ("06", "Network challenges"),
    ("07", "Wildfire sensing"), ("08", "Signals & electronics"), ("09", "Systems & structures"),
    ("10", "Expression calculator"),
]
# hero layout: 01-05 down the left, 06-10 down the right
HERO_ORDER = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]


def hero():
    p = L
    W, H, cx, cy, hf = 680, 600, 340, 300, 85
    o = []
    # instrument reticle
    o.append(circ(cx, cy, 196, fill="none", stroke=p["line"], stroke_dasharray="2 7"))
    o.append(circ(cx, cy, 132, fill="none", stroke=p["line"]))
    for k in range(48):
        ang = math.radians(k * 7.5)
        r1, r2 = (188, 204) if k % 6 == 0 else (193, 199)
        o.append(line(n(cx + r1 * math.cos(ang)), n(cy + r1 * math.sin(ang)),
                      n(cx + r2 * math.cos(ang)), n(cy + r2 * math.sin(ang)), stroke=p["line"]))
    for (x, y) in [(340, 30), (340, 570)]:
        o.append(path(f"M{x - 7},{y} h14 M{x},{y - 7} v14", stroke=p["mute"], stroke_width=".8"))

    # decorative stubs from unused pins
    offs = [-63, -45, -27, -9, 9, 27, 45, 63]
    stubs = []
    ends = []
    for off, ln in {-63: 22, -27: 46, -9: 28, 9: 28, 27: 46, 63: 22}.items():      # top and bottom edges
        ends += [(cx + off, cy - hf, cx + off, cy - hf - ln), (cx + off, cy + hf, cx + off, cy + hf + ln)]
    for off, ln in {-45: 26, -27: 44, 9: 28, 27: 44, 45: 26}.items():               # left and right edges
        ends += [(cx - hf, cy + off, cx - hf - ln, cy + off), (cx + hf, cy + off, cx + hf + ln, cy + off)]
    for (x1, y1, x2, y2) in ends:
        stubs.append(line(x1, y1, x2, y2, stroke=p["line"], stroke_width="1.2"))
        stubs.append(circ(x2, y2, 2.4, fill=p["bg"], stroke=p["mute"], stroke_width="1"))
    o.append(g(stubs))

    # labelled traces: chip -> via -> label
    left = [
        (f"M{cx - 45},{cy - hf} V106 l-42,-42 H170", 64),
        (f"M{cx - hf},{cy - 63} H236 l-61,-61 H170", 176),
        (f"M{cx - hf},{cy - 9} H170", 291),
        (f"M{cx - hf},{cy + 63} H236 l-61,61 H170", 424),
        (f"M{cx - 45},{cy + hf} V494 l-42,42 H170", 536),
    ]
    right = [
        (f"M{cx + 45},{cy - hf} V106 l42,-42 H510", 64),
        (f"M{cx + hf},{cy - 63} H444 l61,-61 H510", 176),
        (f"M{cx + hf},{cy - 9} H510", 291),
        (f"M{cx + hf},{cy + 63} H444 l61,61 H510", 424),
        (f"M{cx + 45},{cy + hf} V494 l42,42 H510", 536),
    ]
    for i, ((d, y), (num, name)) in enumerate(zip(left + right, [PROJECTS[k] for k in HERO_ORDER])):
        is_left = i < 5
        vx = 170 if is_left else 510
        tx = 154 if is_left else 526
        anchor = "end" if is_left else "start"
        inner = [
            path(d, stroke=p["ink"], stroke_width="1.4", class_="hx-trace"),
            path(d, stroke=p["teal2"], stroke_width="2.6", stroke_linecap="round", pathLength="100",
                 stroke_dasharray="7 93", stroke_dashoffset="-46", class_=f"pulse pulse-{i}"),
            circ(vx, y, 5, fill=p["bg"], stroke=p["ink"], stroke_width="1.4", class_="hx-via"),
            circ(vx, y, 1.8, fill=p["teal"]),
            g([
                t(tx, y + 8, num, 26, p["ink"], anchor, font_family=SERIF, class_="hx-num"),
                t(tx, y + 27, name, 11.5, p["mute"], anchor, class_="hx-name"),
            ], class_="hx-label"),
        ]
        o.append(f'<a href="#p{num}" class="hx" aria-label="Project {num}: {html.escape(name)}">{"".join(inner)}</a>')

    # chip
    chip = [rect(cx - hf, cy - hf, 2 * hf, 2 * hf, rx=12, fill=p["ink"])]
    for off in offs:
        chip.append(rect(cx + off - 3, cy - hf - 5, 6, 7, fill=p["mute"]))
        chip.append(rect(cx + off - 3, cy + hf - 2, 6, 7, fill=p["mute"]))
        chip.append(rect(cx - hf - 5, cy + off - 3, 7, 6, fill=p["mute"]))
        chip.append(rect(cx + hf - 2, cy + off - 3, 7, 6, fill=p["mute"]))
    chip.append(rect(cx - hf + 13, cy - hf + 13, 2 * hf - 26, 2 * hf - 26, rx=5, fill="none",
                     stroke=D["teal"], stroke_opacity=".55"))
    chip.append(circ(cx - hf + 24, cy - hf + 24, 3, fill=D["teal"]))
    chip.append(t(cx, cy + 20, "JE", 68, "#F4F0E6", "middle", font_family=SERIF, font_weight="400",
                  letter_spacing="1"))
    chip.append(t(cx, cy + 48, "COMPUTER ENGINEERING", 7.5, D["mute"], "middle", letter_spacing="1.6"))
    o.append(g(chip))
    o.append(t(24, 590, "FIG. 00   PROJECT INDEX", 9, p["mute"], letter_spacing="1.4", class_="hx-cap"))
    save("hero", W, H, o, "Project index drawn as a processor with ten labelled traces", "", p, linked=True)


# ------------------------------------------------------------ 04 FPGA panels
STATES = [("S0", "NS green", "EW red", "g", "r"), ("S1", "NS yellow", "EW red", "y", "r"),
          ("S2", "NS red", "EW green", "r", "g"), ("S3", "NS red", "EW yellow", "r", "y")]


def fsm():
    p = D
    W, H, w, h = 380, 330, 148, 74
    pos = [(16, 34), (216, 34), (216, 216), (16, 216)]
    o = [f"<defs>{arrow_marker('fsm-ar', p['mute'])}</defs>"]
    o.append(path("M40,8 V32", stroke=p["mute"], stroke_width="1.3", marker_end="url(#fsm-ar)"))
    o.append(t(50, 17, "reset", 11, p["mute"]))
    arrows = ["M164,71 H214", "M290,108 V214", "M216,253 H166", "M90,216 V110"]
    for d in arrows:
        o.append(path(d, stroke=p["mute"], stroke_width="1.3", marker_end="url(#fsm-ar)"))
    for i, ((x, y), (sn, l1, l2, ns, ew)) in enumerate(zip(pos, STATES)):
        box = [rect(x, y, w, h, rx=8, fill=p["panel"], stroke=p["line"], stroke_width="1.4", class_="st-box"),
               t(x + 14, y + 24, sn, 14, p["teal"], font_weight="500"),
               t(x + 14, y + 44, l1, 11.5, p["ink"]),
               t(x + 14, y + 60, l2, 11.5, p["mute"])]
        for col, lit in ((0, ns), (1, ew)):
            for row, c in enumerate("ryg"):
                box.append(circ(x + 112 + col * 16, y + 20 + row * 16, 4.6,
                                fill=LAMP[c] if c == lit else LAMP["off"]))
        o.append(g(box, class_=f"st st{i}"))
    o.append(t(190, 320, "Illustrative four-state sequence", 11, p["mute"], "middle"))
    save("fpga-fsm", W, H, o, "State transition diagram",
         "Four states in a loop: north-south green, north-south yellow, east-west green, east-west yellow. "
         "A reset arrow enters the first state.", p)


def board():
    p = D
    W, H = 380, 330
    o = [rect(14, 36, 352, 258, rx=9, fill="#103336", stroke=p["teal2"], stroke_width="1.4")]
    for (x, y) in [(26, 48), (354, 48), (26, 282), (354, 282)]:
        o.append(circ(x, y, 4, fill=p["bg"], stroke=p["teal2"]))
    o.append(t(40, 66, "BASYS 3  ·  stylized", 9.5, "#8FD3C9", letter_spacing="1.2"))
    o.append(rect(40, 26, 34, 18, rx=2, fill=p["mute"]))                       # USB
    o.append(rect(150, 28, 76, 14, rx=2, fill=p["soft"], stroke=p["line"]))    # VGA
    o.append(rect(300, 30, 34, 10, rx=2, fill=p["soft"], stroke=p["line"]))    # power
    for y in (104, 176):                                                       # Pmod headers
        for x in (14, 354):
            o.append(rect(x, y, 12, 52, fill=p["deep"], stroke=p["line"]))
            for k in range(6):
                o.append(circ(x + 6, y + 6 + k * 8, 1.4, fill=p["mute"]))
    # FPGA package
    for k in range(9):
        o.append(line(152 + k * 9.5, 90, 152 + k * 9.5, 182, stroke=p["teal2"], stroke_width="1.6"))
        o.append(line(144, 98 + k * 9.5, 236, 98 + k * 9.5, stroke=p["teal2"], stroke_width="1.6"))
    o.append(rect(150, 96, 80, 80, rx=4, fill=p["deep"], stroke=p["teal"], stroke_width="1.4"))
    o.append(t(190, 132, "ARTIX-7", 9, p["ink"], "middle", letter_spacing="1"))
    o.append(t(190, 146, "FPGA", 8.5, p["mute"], "middle", letter_spacing="1.4"))
    # seven-segment block
    o.append(rect(262, 96, 86, 42, rx=3, fill=p["deep"], stroke=p["line"]))
    for k in range(4):
        x = 269 + k * 19.5
        o.append(path(f"M{n(x)},103 h11 v14 h-11 z M{n(x)},117 h11 v14 h-11 z", stroke=p["line"], stroke_width="1.3"))
    # buttons
    for (x, y) in [(304, 154), (286, 172), (304, 172), (322, 172), (304, 190)]:
        o.append(circ(x, y, 7, fill=p["soft"], stroke=p["mute"]))
    # traces from the package to the six LEDs used by the controller
    names = ["ns-r", "ns-y", "ns-g", "ew-r", "ew-y", "ew-g"]
    for i, nm in enumerate(names):
        sx, lx, ry = 172 + i * 9.5, 240 + i * 20, 234 - i * 5
        o.append(path(f"M{n(sx)},182 V{ry} H{lx} V243", stroke="#3FA79C", stroke_width="1.1", class_=f"tr tr-{nm}"))
    # LED and switch rows
    for k in range(16):
        x = 40 + k * 20
        cls = f"led l-{names[k - 10]}" if k >= 10 else "led"
        o.append(rect(x - 4, 243, 8, 6, rx=1, fill=LAMP["off"], stroke=p["line"], stroke_width=".6", class_=cls))
        o.append(rect(x - 4.5, 258, 9, 15, rx=1.5, fill=p["deep"], stroke=p["line"], stroke_width=".8"))
        o.append(rect(x - 2.5, 266, 5, 5, fill=p["mute"]))
    o.append(t(260, 287, "NS  R Y G", 9, "#8FD3C9", "middle", letter_spacing=".6"))
    o.append(t(320, 287, "EW  R Y G", 9, "#8FD3C9", "middle", letter_spacing=".6"))
    o.append(t(40, 287, "LEDs and switches", 9, p["mute"], letter_spacing=".6"))
    o.append(t(190, 320, "Outputs drive six LEDs (illustrative mapping)", 11, p["mute"], "middle"))
    save("fpga-board", W, H, o, "Stylized Basys 3 development board",
         "A simplified top view of an FPGA board. Traces run from the FPGA package to six LEDs "
         "that stand for the red, yellow and green lamps of two directions.", p)


def lights():
    p = D
    W, H = 380, 330
    o = [rect(150, 0, 80, 330, fill=p["panel"]), rect(0, 125, 380, 80, fill=p["panel"])]
    o.append(path("M190,0 V118 M190,212 V330 M0,165 H143 M237,165 H380", stroke=p["line"],
                  stroke_width="1.4", stroke_dasharray="9 9"))
    o.append(path("M150,119 H230 M150,211 H230 M144,125 V205 M236,125 V205", stroke=p["mute"], stroke_width="2"))
    # flow chevrons, lit when the direction has green
    ns = "".join(f"M{x - 7},{y + 6} l7,-8 l7,8" for x in (170, 210) for y in (60, 86, 250, 276))
    ew = "".join(f"M{x - 6},{y - 7} l8,7 l-8,7" for y in (145, 185) for x in (52, 84, 286, 318))
    o.append(path(ns, stroke=LAMP["g"], stroke_width="2", stroke_linecap="round", opacity=".12", class_="flow flow-ns"))
    o.append(path(ew, stroke=LAMP["g"], stroke_width="2", stroke_linecap="round", opacity=".12", class_="flow flow-ew"))
    for (hx, hy, key, big, small, tx, anchor) in [
        (250, 10, "ns", "NS", "north–south", 298, "start"), (94, 222, "ew", "EW", "east–west", 84, "end")]:
        o.append(rect(hx, hy, 36, 98, rx=9, fill=p["deep"], stroke=p["line"], stroke_width="1.4"))
        for row, c in enumerate("ryg"):
            o.append(circ(hx + 18, hy + 19 + row * 30, 10.5, fill=LAMP["off"], class_=f"lamp l-{key}-{c}"))
        o.append(t(tx, hy + 24, big, 15, p["ink"], anchor, font_weight="500"))
        o.append(t(tx, hy + 41, small, 11, p["mute"], anchor))
    o.append(t(250, 236, "ACTIVE STATE", 10, p["mute"], letter_spacing="1.4"))
    for i, (sn, l1, l2, _, _) in enumerate(STATES):
        o.append(g([t(250, 284, sn, 46, p["ink"], font_family=SERIF),
                    t(250, 306, f"{l1} · {l2}", 10.5, p["teal"])], class_=f"rd rd{i}"))
    o.append(path("M34,96 V40 M27,50 l7,-11 l7,11", stroke=p["mute"], stroke_width="1.3"))
    o.append(t(34, 30, "N", 10, p["mute"], "middle"))
    o.append(t(52, 96, "Simulated", 11, p["mute"]))
    o.append(t(52, 111, "sequence", 11, p["mute"]))
    save("fpga-lights", W, H, o, "Simulated traffic-light sequence",
         "Plan view of a crossroads with one signal head for north-south traffic and one for east-west traffic.", p)


def timing():
    p = D
    W, H, x0, tw = 760, 196, 108, 40
    seg = [(0, 5, 0), (5, 7, 1), (7, 12, 2), (12, 14, 3), (14, 16, 0)]
    o = []
    for (a_, b_, s) in seg[:4]:
        o.append(rect(x0 + a_ * tw, 14, (b_ - a_) * tw, 160, fill=p["teal"], opacity="0", class_=f"hl hl{s}"))
    for k in range(17):
        o.append(line(x0 + k * tw, 14, x0 + k * tw, 174, stroke=p["line"], stroke_width=".6", stroke_dasharray="2 4"))
    labels = [(42, "clk"), (84, "state"), (124, "NS lamps"), (160, "EW lamps")]
    for (y, s) in labels:
        o.append(t(96, y, s, 10.5, p["mute"], "end"))
    d = f"M{x0},48"
    for k in range(16):
        x = x0 + k * tw
        d += f" V28 H{x + tw // 2} V48 H{x + tw}"
    o.append(path(d, stroke=p["ink"], stroke_width="1.3"))
    for (a_, b_, s) in seg:
        xa, xb = x0 + a_ * tw, x0 + b_ * tw
        o.append(path(f"M{xa},80 l6,-11 H{xb - 6} l6,11 l-6,11 H{xa + 6} Z", stroke=p["teal"], stroke_width="1.2",
                      fill=p["wash"]))
        o.append(t((xa + xb) / 2, 84, f"S{s}", 10.5, p["ink"], "middle"))
    ns = [(0, 5, "g"), (5, 7, "y"), (7, 14, "r"), (14, 16, "g")]
    ew = [(0, 7, "r"), (7, 12, "g"), (12, 14, "y"), (14, 16, "r")]
    for (y, row) in ((112, ns), (148, ew)):
        for (a_, b_, c) in row:
            o.append(rect(x0 + a_ * tw + 1, y, (b_ - a_) * tw - 2, 16, rx=3, fill=LAMP[c], opacity=".88"))
    o.append(t(x0 + 16 * tw, 190, "clock ticks, illustrative timing", 9.5, p["mute"], "end"))
    save("fpga-timing", W, H, o, "Timing diagram",
         "Rows for the clock, the state register and the lamp colors of each direction across sixteen clock ticks.", p)


# ------------------------------------------------------------- 06 network
def topology():
    p = L
    W, H = 760, 470
    o = []
    seg = [("Engineering", "192.168.50.0/25", "126 usable hosts", 110, 3, "host"),
           ("Operations", "192.168.50.128/26", "62 usable hosts", 290, 2, "host"),
           ("Guest", "192.168.50.192/27", "30 usable hosts", 470, 2, "host"),
           ("Servers", "192.168.50.224/28", "14 usable hosts", 650, 2, "server")]
    ports = [350, 370, 390, 410]
    levels = [232, 252, 252, 232]
    wires = [path("M380,62 V100", stroke=p["ink"], stroke_width="1.3"),
             path("M380,138 V181", stroke=p["ink"], stroke_width="1.3")]
    for (name, net, hosts, x, cnt, kind), px, lv in zip(seg, ports, levels):
        wires.append(path(f"M{px},211 V{lv} H{x} V285", stroke=p["ink"], stroke_width="1.3"))
        xs = [x - 36, x, x + 36] if cnt == 3 else [x - 18, x + 18]
        for hx in xs:
            wires.append(path(f"M{x},311 V330 H{hx} V346", stroke=p["ink"], stroke_width="1.1"))
    o.append(g(wires))
    # highlighted routes
    permit = "M74,346 V330 H110 V232 H350 V200 H410 V232 H650 V330 H632 V346"
    deny = "M452,346 V330 H470 V252 H390 V200 H410 V232 H650 V262"
    o.append(path(permit, stroke=p["teal2"], stroke_width="3.2", stroke_linejoin="round", opacity=".28",
                  class_="route route-permit"))
    o.append(path(deny, stroke=p["red"], stroke_width="3.2", stroke_linejoin="round", opacity=".28",
                  stroke_dasharray="6 5", class_="route route-deny"))
    o.append(path(permit, stroke=p["teal"], stroke_width="4", stroke_linecap="round", pathLength="100",
                  stroke_dasharray="3 97", stroke_dashoffset="-30", class_="pkt pkt-permit"))
    o.append(path(deny, stroke=p["red"], stroke_width="4", stroke_linecap="round", pathLength="100",
                  stroke_dasharray="4 96", stroke_dashoffset="-40", class_="pkt pkt-deny"))
    # internet
    o.append(path("M346,62 a16,16 0 0 1 6,-30 a22,22 0 0 1 42,-6 a18,18 0 0 1 22,22 a14,14 0 0 1 -6,14 Z",
                  fill=p["bg"], stroke=p["ink"], stroke_width="1.3"))
    o.append(t(380, 51, "Internet", 12, p["ink"], "middle"))
    # router
    o.append(circ(380, 119, 20, fill=p["bg"], stroke=p["ink"], stroke_width="1.4"))
    o.append(path("M368,119 H392 M388,115 l5,4 l-5,4 M380,107 V131 M376,111 l4,-5 l4,5", stroke=p["teal"], stroke_width="1.4"))
    o.append(t(410, 116, "R1  edge router", 12, p["ink"]))
    o.append(t(410, 132, "transit 192.168.50.240/30", 11, p["mute"]))
    # core switch
    o.append(rect(332, 181, 96, 30, rx=5, fill=p["bg"], stroke=p["ink"], stroke_width="1.4"))
    o.append(path("M346,191 h22 m-5,-4 l5,4 l-5,4 M414,201 h-22 m5,-4 l-5,4 l5,4", stroke=p["teal"], stroke_width="1.3"))
    o.append(t(440, 193, "SW-CORE", 12, p["ink"]))
    o.append(t(440, 208, "layer 3 switch", 11, p["mute"]))
    for (name, net, hosts, x, cnt, kind) in seg:
        o.append(rect(x - 32, 285, 64, 26, rx=4, fill=p["bg"], stroke=p["ink"], stroke_width="1.3"))
        o.append(path(f"M{x - 20},294 h16 m-4,-3 l4,3 l-4,3 M{x + 20},302 h-16 m4,-3 l-4,3 l4,3", stroke=p["teal"],
                      stroke_width="1.1"))
        xs = [x - 36, x, x + 36] if cnt == 3 else [x - 18, x + 18]
        for hx in xs:
            if kind == "host":
                o.append(rect(hx - 12, 346, 24, 17, rx=2, fill=p["bg"], stroke=p["ink"], stroke_width="1.2"))
                o.append(path(f"M{hx - 7},368 h14 M{hx},363 v5", stroke=p["ink"], stroke_width="1.2"))
            else:
                o.append(rect(hx - 10, 346, 20, 26, rx=2, fill=p["bg"], stroke=p["ink"], stroke_width="1.2"))
                o.append(path(f"M{hx - 6},353 h12 M{hx - 6},359 h12 M{hx - 6},365 h12", stroke=p["teal"], stroke_width="1.1"))
        o.append(t(x, 402, name, 20, p["ink"], "middle", font_family=SERIF))
        o.append(t(x, 421, net, 11.5, p["teal"], "middle"))
        o.append(t(x, 437, hosts, 11, p["mute"], "middle"))
    # ACL marker on the server branch
    o.append(circ(650, 262, 10, fill=p["bg"], stroke=p["ink"], stroke_width="1.4"))
    o.append(path("M645,258 h10 M646,262 h8 M648,266 h4", stroke=p["ink"], stroke_width="1.2"))
    o.append(path("M644,256 l12,12 M656,256 l-12,12", stroke=p["red"], stroke_width="2.2", stroke_linecap="round",
                  opacity="0", class_="blocked"))
    o.append(t(667, 259, "ACL", 12, p["ink"], font_weight="500"))
    o.append(t(667, 274, "inbound filter", 11, p["mute"]))
    o.append(t(24, 463, "Illustrative addresses and devices. Unrelated to the challenge networks.", 11, p["mute"]))
    save("network-topology", W, H, o, "Illustrative corporate network topology",
         "An edge router connects the internet to a core switch. Four subnets hang off the core: Engineering, "
         "Operations, Guest and Servers. A permitted path runs from Engineering to Servers. A second path from "
         "Guest is stopped at an access control list in front of the servers.", p)


# ------------------------------------------------------------- 07 wildfire
def forest():
    p = L
    W, H = 520, 400
    rnd = random.Random(7)
    o = []

    def loop(cx, cy, R, ph):
        pts = []
        for k in range(72):
            th = 2 * math.pi * k / 72
            r = R * (1 + 0.11 * math.sin(3 * th + ph) + 0.06 * math.sin(5 * th + 2 * ph))
            pts.append(f"{n(cx + 1.18 * r * math.cos(th))},{n(cy + 0.86 * r * math.sin(th))}")
        return "M" + " L".join(pts) + " Z"

    cont = [loop(185, 222, R, 0.6) for R in (26, 54, 84, 116, 150)]
    cont += [loop(452, 92, R, 2.1) for R in (20, 42, 66)]
    o.append(path(" ".join(cont), stroke=p["line"], stroke_width="1"))
    nodes = {1: (64, 306), 2: (126, 172), 3: (204, 296), 4: (236, 122), 5: (296, 224),
             6: (318, 340), 7: (372, 150), 8: (424, 262)}
    gw = (452, 92)
    parent = {1: 3, 3: 5, 2: 4, 4: 7, 5: 7, 6: 8, 8: 7, 7: 0}
    keep_out = list(nodes.values()) + [gw, (204, 262), (120, 372)]
    trees = []
    while len(trees) < 120:
        x, y = rnd.uniform(10, 510), rnd.uniform(12, 352)
        if any(math.hypot(x - kx, y - ky) < 26 for kx, ky in keep_out):
            continue
        if any(math.hypot(x - tx, y - ty) < 15 for tx, ty in trees):
            continue
        trees.append((x, y))
    o.append(path("".join(f"M{n(x)},{n(y - 7)} l4.2,8 h-8.4 Z" for x, y in trees), fill="#8DB1A4", opacity=".5",
                  stroke="none"))
    alert_path = {3, 5, 7}
    label_at = {1: (-2, -13, "middle"), 2: (-11, -9, "end"), 3: (-11, -10, "end"), 4: (0, -13, "middle"),
                5: (-12, -8, "end"), 6: (-12, 5, "end"), 7: (-10, -11, "end"), 8: (13, 5, "start")}
    for c, par in parent.items():
        x1, y1 = nodes[c]
        x2, y2 = gw if par == 0 else nodes[par]
        hot = c in alert_path
        o.append(line(x1, y1, x2, y2, stroke=p["amber"] if hot else p["teal2"], stroke_width="1.2",
                      stroke_dasharray="3 4"))
        o.append(path(f"M{x1},{y1} L{x2},{y2}", stroke=p["amber"] if hot else p["teal"], stroke_width="3.4",
                      stroke_linecap="round", pathLength="100", stroke_dasharray="6 94", stroke_dashoffset="-45",
                      class_=f"hop hop-{c}" + (" hop-hot" if hot else "")))
    for k, (x, y) in nodes.items():
        col = p["amber"] if k == 3 else p["teal"]
        o.append(circ(x, y, 7, fill="none", stroke=col, stroke_width="1.2", opacity=".5",
                      class_=f"ripple ripple-{k}" + (" ripple-hot" if k == 3 else "")))
        o.append(circ(x, y, 6.5, fill=p["bg"], stroke=col, stroke_width="1.7"))
        o.append(circ(x, y, 2.4, fill=col))
        lx, ly, la = label_at[k]
        o.append(t(x + lx, y + ly, f"N{k}", 10.5, p["ink"], la))
    # measurement chip on the node with an elevated reading
    o.append(rect(150, 316, 124, 35, rx=4, fill=p["amberw"], stroke=p["amber"], stroke_width="1"))
    o.append(t(158, 330, "elevated reading", 10.5, p["amber"], font_weight="500"))
    o.append(t(158, 344, "temp ↑  humidity ↓", 10, p["amber"]))
    o.append(path("M204,303 V316", stroke=p["amber"], stroke_width="1"))
    # gateway mast
    gx, gy = gw
    o.append(path(f"M{gx - 9},{gy + 12} L{gx},{gy - 14} L{gx + 9},{gy + 12} M{gx - 5},{gy + 2} h10", stroke=p["ink"],
                  stroke_width="1.6"))
    o.append(path(f"M{gx - 9},{gy - 20} a13,13 0 0 1 18,0 M{gx - 15},{gy - 26} a21,21 0 0 1 30,0", stroke=p["ink"],
                  stroke_width="1.3"))
    o.append(circ(gx, gy - 14, 2.6, fill=p["ink"]))
    o.append(t(gx + 16, gy + 5, "Gateway", 12, p["ink"], font_weight="500"))
    o.append(rect(0, 362, W, 38, fill=p["bg"], opacity=".86"))
    o.append(circ(22, 381, 5, fill=p["bg"], stroke=p["teal"], stroke_width="1.5"))
    o.append(t(34, 385, "sensor node", 10.5, p["mute"]))
    o.append(line(122, 381, 150, 381, stroke=p["teal2"], stroke_width="1.2", stroke_dasharray="3 4"))
    o.append(t(158, 385, "radio hop", 10.5, p["mute"]))
    o.append(path("M236,376 l4.2,8 h-8.4 Z", fill="#8DB1A4", stroke="none"))
    o.append(t(248, 385, "tree cover", 10.5, p["mute"]))
    o.append(t(W - 14, 385, "illustrative terrain", 10.5, p["mute"], "end"))
    save("wildfire-network", W, H, o, "Concept of a forest sensor network",
         "Eight sensor nodes spread across wooded terrain relay readings hop by hop to a gateway on high ground. "
         "One node shows an elevated reading and its route to the gateway is highlighted.", p)


# ---------------------------------------------------- 08 signals and logic
BITS = [1, 0, 1, 1, 0, 0, 1, 0]


def fsk():
    p = D
    W, H, x0, bw = 760, 330, 108, 80
    o = []
    for k in range(9):
        o.append(line(x0 + k * bw, 10, x0 + k * bw, 312, stroke=p["line"], stroke_width=".7", stroke_dasharray="2 5"))
    for (y, s1, s2) in [(46, "bits", ""), (118, "FSK signal", "two tones"), (214, "matched", "filters"),
                        (296, "decision", "")]:
        o.append(t(96, y, s1, 10.5, p["mute"], "end"))
        if s2:
            o.append(t(96, y + 13, s2, 10.5, p["mute"], "end"))
    # bit stream
    d = f"M{x0},{58 if BITS[0] == 0 else 30}"
    for k, b in enumerate(BITS):
        y = 30 if b else 58
        d += f" V{y} H{x0 + (k + 1) * bw}"
        o.append(t(x0 + k * bw + bw / 2, 20, b, 11, p["ink"], "middle"))
    o.append(path(d, stroke=p["ink"], stroke_width="1.5"))
    # FSK waveform: 2 cycles per bit for 0, 4 cycles per bit for 1
    pts = []
    for k, b in enumerate(BITS):
        cyc = 4 if b else 2
        for s in range(64):
            x = x0 + k * bw + s * bw / 64
            y = 118 - 28 * math.sin(2 * math.pi * cyc * s / 64)
            pts.append(f"{n(x)},{n(y)}")
    pts.append(f"{x0 + 8 * bw},118")
    o.append(path("M" + " L".join(pts), stroke=p["teal"], stroke_width="1.5", stroke_linejoin="round"))
    # integrate-and-dump outputs of the two matched filters
    base, peak = 246, 190
    d1, d0 = "", ""
    for k, b in enumerate(BITS):
        xa, xb = x0 + k * bw, x0 + (k + 1) * bw
        hi = f"M{xa},{base} L{xb},{peak}"
        lo = f"M{xa},{base} " + " ".join(
            f"L{n(xa + s * bw / 16)},{n(base - 5 * math.sin(math.pi * s / 16) * math.sin(math.pi * s / 4) ** 2)}"
            for s in range(1, 17))
        d1 += hi if b else lo
        d0 += lo if b else hi
        o.append(circ(xb, peak, 3.6, fill=p["teal"] if b else p["amber"]))
        o.append(t(xa + bw / 2, 300, b, 14, p["ink"], "middle", font_weight="500"))
        o.append(path(f"M{xa + bw / 2 + 12},297 l3,3 l6,-7", stroke=p["teal"], stroke_width="1.4"))
    o.append(line(x0, base, x0 + 8 * bw, base, stroke=p["line"], stroke_width=".8"))
    o.append(path(d1, stroke=p["teal"], stroke_width="1.5"))
    o.append(path(d0, stroke=p["amber"], stroke_width="1.5"))
    o.append(line(x0 + 6, 266, x0 + 26, 266, stroke=p["teal"], stroke_width="1.6"))
    o.append(t(x0 + 32, 270, "filter for tone f₁", 9.5, p["mute"]))
    o.append(line(x0 + 176, 266, x0 + 196, 266, stroke=p["amber"], stroke_width="1.6"))
    o.append(t(x0 + 202, 270, "filter for tone f₀", 9.5, p["mute"]))
    o.append(t(x0 + 8 * bw, 270, "sampled at the end of each bit", 9.5, p["mute"], "end"))
    o.append(line(x0, 8, x0, 314, stroke=p["ink"], stroke_width="1.2", opacity="0", class_="scan"))
    o.append(t(x0 + 8 * bw, 326, "generated illustration, not captured lab data", 9.5, p["mute"], "end"))
    save("signals-fsk", W, H, o, "Frequency-shift keying and matched-filter detection",
         "Eight bits are shown as a square wave, then as a signal that switches between a low tone and a high tone. "
         "Two matched-filter outputs ramp up when their tone is present. The larger output at the end of each bit "
         "gives the recovered bit.", p)


def receiver():
    p = D
    W, H = 400, 232
    o = [f"<defs>{arrow_marker('rx-ar', p['mute'])}</defs>"]
    o.append(t(12, 120, "r(t)", 12, p["ink"]))
    o.append(path("M46,116 H66 M66,116 V62 H96 M66,116 V170 H96", stroke=p["mute"], stroke_width="1.3"))
    o.append(circ(66, 116, 2.6, fill=p["mute"]))
    for (y, tone, col, oy, ly) in [(62, "f₁", p["teal"], 22, 16), (170, "f₀", p["amber"], 210, 224)]:
        o.append(circ(110, y, 13, fill=p["panel"], stroke=col, stroke_width="1.4"))
        o.append(path(f"M103,{y - 7} l14,14 M117,{y - 7} l-14,14", stroke=col, stroke_width="1.4"))
        o.append(path(f"M110,{oy} V{y - 15 if oy < y else y + 15}", stroke=p["mute"], stroke_width="1.2",
                      marker_end="url(#rx-ar)"))
        o.append(t(110, ly, f"cos 2π{tone}t", 10.5, col, "middle"))
        o.append(path(f"M123,{y} H148", stroke=p["mute"], stroke_width="1.3", marker_end="url(#rx-ar)"))
        o.append(rect(150, y - 18, 74, 36, rx=5, fill=p["panel"], stroke=p["line"], stroke_width="1.3"))
        o.append(t(187, y - 2, "integrate", 10, p["ink"], "middle"))
        o.append(t(187, y + 11, "over one bit", 9, p["mute"], "middle"))
        o.append(path(f"M224,{y} H246", stroke=p["mute"], stroke_width="1.3"))
        o.append(path(f"M246,{y} l12,-8", stroke=p["ink"], stroke_width="1.4"))
        o.append(circ(246, y, 2.3, fill=p["ink"]))
        o.append(circ(260, y, 2.3, fill=p["ink"]))
        o.append(path(f"M260,{y} H284 V{116 - 10 if y < 116 else 116 + 10} H298", stroke=p["mute"], stroke_width="1.3",
                      marker_end="url(#rx-ar)"))
    o.append(t(253, 122, "sample", 9, p["mute"], "middle"))
    o.append(rect(300, 94, 62, 44, rx=5, fill=p["wash"], stroke=p["teal"], stroke_width="1.3"))
    o.append(t(331, 113, "pick the", 10, p["ink"], "middle"))
    o.append(t(331, 127, "larger", 10, p["ink"], "middle"))
    o.append(path("M362,116 H388", stroke=p["mute"], stroke_width="1.3", marker_end="url(#rx-ar)"))
    o.append(t(388, 104, "bit", 10.5, p["ink"], "end"))
    save("signals-receiver", W, H, o, "Block diagram of a two-tone receiver",
         "The received signal splits into two branches. Each branch multiplies by one tone, integrates over one "
         "bit and is sampled. A comparison picks the larger branch and outputs the bit.", p)


def adder():
    p = D
    W, H = 400, 232
    o = [f"<defs>{arrow_marker('ad-ar', p['mute'])}{arrow_marker('ad-hot', p['amber'])}</defs>"]
    A, B, S = [0, 1, 1, 1], [0, 0, 0, 1], [1, 0, 0, 0]          # most significant bit first
    xs = [34, 124, 214, 304]
    o.append(t(12, 18, "A = 0111 (7)    B = 0001 (1)", 10.5, p["ink"]))
    o.append(t(388, 18, "S = 1000 (8)", 10.5, p["teal"], "end"))
    for i, x in enumerate(xs):
        bit = 3 - i
        o.append(rect(x, 78, 62, 62, rx=6, fill=p["panel"], stroke=p["line"], stroke_width="1.4"))
        o.append(t(x + 31, 105, "full", 10, p["mute"], "middle"))
        o.append(t(x + 31, 119, "adder", 10, p["mute"], "middle"))
        for (dx, lab, val) in ((17, f"A{bit}", A[i]), (45, f"B{bit}", B[i])):
            o.append(path(f"M{x + dx},52 V76", stroke=p["mute"], stroke_width="1.2", marker_end="url(#ad-ar)"))
            o.append(t(x + dx, 46, val, 12, p["ink"], "middle", font_weight="500"))
            o.append(t(x + dx, 33, lab, 8.5, p["mute"], "middle"))
        o.append(path(f"M{x + 31},140 V164", stroke=p["mute"], stroke_width="1.2", marker_end="url(#ad-ar)"))
        o.append(t(x + 31, 180, S[i], 13, p["teal"], "middle", font_weight="500"))
        o.append(t(x + 31, 193, f"S{bit}", 8.5, p["mute"], "middle"))
    # carry chain, least significant stage on the right
    o.append(path("M392,109 H368", stroke=p["mute"], stroke_width="1.2", marker_end="url(#ad-ar)"))
    o.append(t(386, 100, "0", 10.5, p["mute"], "middle"))
    for k, x in enumerate([304, 214, 124]):
        o.append(path(f"M{x},109 H{x - 26}", stroke=p["amber"], stroke_width="1.8", marker_end="url(#ad-hot)",
                      class_=f"cy cy{k + 1}"))
        o.append(t(x - 14, 100, "1", 11, p["amber"], "middle", font_weight="500"))
    o.append(path("M34,109 H10", stroke=p["mute"], stroke_width="1.2", marker_end="url(#ad-ar)"))
    o.append(t(21, 100, "0", 10.5, p["mute"], "middle"))
    o.append(t(200, 222, "carry ripples right to left  ·  each stage: 2 XOR, 2 AND, 1 OR", 9.5, p["mute"], "middle"))
    save("logic-adder", W, H, o, "Four-bit ripple-carry adder",
         "Four full adders in a row add 0111 and 0001. A carry of one passes through three stages from right to "
         "left and the sum is 1000.", p)


# --------------------------------------------------------- 09 systems
def linked_list():
    p = L
    W, H = 400, 150
    o = [f"<defs>{arrow_marker('ll-ar', p['ink'])}</defs>"]
    vals, xs = [12, 7, 3, 9], [28, 120, 212, 304]
    o.append(t(28, 28, "head", 12, p["teal"], font_weight="500"))
    o.append(path("M44,34 V60", stroke=p["teal"], stroke_width="1.3", marker_end="url(#ll-ar)"))
    for i, (v, x) in enumerate(zip(vals, xs)):
        box = [rect(x, 62, 66, 36, rx=4, fill=p["bg"], stroke=p["ink"], stroke_width="1.4", class_="nd-box"),
               line(x + 42, 62, x + 42, 98, stroke=p["ink"], stroke_width="1.2"),
               t(x + 21, 85, v, 13, p["ink"], "middle", font_weight="500"),
               t(x + 21, 115, "value", 10.5, p["mute"], "middle"),
               t(x + 55, 115, "next", 10.5, p["mute"], "middle")]
        if i < 3:
            box.append(circ(x + 54, 80, 2.6, fill=p["ink"]))
            box.append(path(f"M{x + 54},80 H{x + 90}", stroke=p["ink"], stroke_width="1.3", marker_end="url(#ll-ar)"))
        else:
            box.append(path(f"M{x + 44},96 L{x + 64},64", stroke=p["ink"], stroke_width="1.2"))
            box.append(t(x + 54, 130, "NULL", 10.5, p["mute"], "middle"))
        o.append(g(box, class_=f"nd nd{i}"))
    o.append(t(28, 144, "Traverse: follow next until NULL", 11, p["mute"]))
    save("systems-list", W, H, o, "Singly linked list",
         "A head pointer leads to four nodes. Each node holds a value and a pointer to the next node. "
         "The last pointer is NULL.", p)


def memory():
    p = L
    W, H, x0, cw = 400, 150, 30, 17
    o = [f"<defs>{arrow_marker('mm-ar', p['teal'])}</defs>"]
    for k in range(20):
        o.append(rect(x0 + k * cw, 70, cw, 30, fill=p["bg"], stroke=p["line"], stroke_width=".8"))
    blocks = [(1, 3, "node 1", True), (6, 3, "node 3", True), (10, 3, "freed", False), (15, 3, "node 2", True)]
    for (s, ln, lab, live) in blocks:
        x = x0 + s * cw
        if live:
            o.append(rect(x, 70, ln * cw, 30, fill=p["wash"], stroke=p["teal"], stroke_width="1.4"))
        else:
            o.append(rect(x, 70, ln * cw, 30, fill=p["soft"], stroke=p["mute"], stroke_width="1.2", stroke_dasharray="3 3"))
        o.append(t(x + ln * cw / 2, 116, lab, 11, p["ink"] if live else p["mute"], "middle"))
    c1, c2, c3 = x0 + 2.5 * cw, x0 + 16.5 * cw, x0 + 7.5 * cw
    o.append(path(f"M{n(c1)},68 C{n(c1 + 40)},20 {n(c2 - 40)},20 {n(c2 - 3)},66", stroke=p["teal"], stroke_width="1.3",
                  marker_end="url(#mm-ar)"))
    o.append(path(f"M{n(c2 - 8)},68 C{n(c2 - 40)},42 {n(c3 + 40)},42 {n(c3 + 3)},66", stroke=p["teal"], stroke_width="1.3",
                  marker_end="url(#mm-ar)"))
    o.append(t(x0, 20, "List order follows pointers, not addresses", 11, p["mute"]))
    o.append(t(x0, 144, "low address", 10.5, p["mute"]))
    o.append(t(x0 + 20 * cw, 144, "high address", 10.5, p["mute"], "end"))
    save("systems-memory", W, H, o, "Heap memory with allocated and freed blocks",
         "A strip of memory holds three allocated list nodes and one freed block. Pointers jump from node one to "
         "node two to node three regardless of where each block sits.", p)


def heap():
    p = L
    W, H = 400, 296
    vals = [12, 7, 9, 5, 7, 3, 0, -2, 3]
    pos = [(200, 34), (110, 90), (290, 90), (62, 146), (158, 146), (242, 146), (338, 146), (34, 202), (90, 202)]
    order = [0, 2, 1, 4, 3, 5, 8, 6, 7]                # removal order, largest first
    o = []
    for i in range(1, 9):
        (x1, y1), (x2, y2) = pos[(i - 1) // 2], pos[i]
        o.append(line(x1, y1, x2, y2, stroke=p["ink"], stroke_width="1.2"))
    for i, ((x, y), v) in enumerate(zip(pos, vals)):
        rank = order.index(i)
        o.append(g([circ(x, y, 17, fill=p["wash"] if i == 0 else p["bg"], stroke=p["teal"] if i == 0 else p["ink"],
                         stroke_width="1.5", class_="hp-dot"),
                    t(x, y + 4.5, str(v).replace("-", "−"), 13, p["ink"], "middle", font_weight="500")],
                   class_=f"hp hp-r{rank}"))
    cw, ax = 38, 29
    for i, v in enumerate(vals):
        o.append(rect(ax + i * cw, 236, cw, 28, fill=p["wash"] if i == 0 else p["bg"], stroke=p["ink"], stroke_width="1.2"))
        o.append(t(ax + i * cw + cw / 2, 255, str(v).replace("-", "−"), 12, p["ink"], "middle", font_weight="500"))
        o.append(t(ax + i * cw + cw / 2, 278, i, 10.5, p["mute"], "middle"))
    o.append(t(ax, 292, "array index", 10.5, p["mute"]))
    o.append(t(ax + 9 * cw, 292, "illustrative values", 10.5, p["mute"], "end"))
    save("systems-heap", W, H, o, "Max-heap drawn as a tree and as an array",
         "Nine values arranged so every parent is at least as large as its children: 12 at the root, then 7 and 9, "
         "then 5, 7, 3 and 0, then negative 2 and 3. The same values appear below as an array.", p)


# ------------------------------------------------------ 02 agent decision path
def agent_path():
    p = D
    W, H = 860, 300
    o = [f"<defs>{arrow_marker('ag-ar', p['mute'])}</defs>"]
    wires = ["M156,62 H176 V107 H194", "M156,152 H176 V107", "M316,107 H344", "M466,107 H504", "M574,107 H634",
             "M704,107 H748", "M540,141 V220", "M670,141 V220"]
    for d in wires:
        o.append(path(d, stroke=p["line"], stroke_width="1.5", marker_end="url(#ag-ar)" if not d.endswith("V107") else None))
    routes = {"a": ("M156,152 H176 V107 H750", p["teal"]), "b": ("M156,152 H176 V107 H540 V222", p["red"]),
              "c": ("M156,152 H176 V107 H670 V222", p["amber"])}
    for k, (d, col) in routes.items():
        o.append(path(d, stroke=col, stroke_width="3.4", stroke_linejoin="round", opacity="0", class_=f"rt rt-{k}"))
        o.append(path(d, stroke="#F4F0E6", stroke_width="4.5", stroke_linecap="round", pathLength="100",
                      stroke_dasharray="3 97", stroke_dashoffset="-22", opacity="0", class_=f"ag-pkt ag-pkt-{k}"))
    # inputs
    o.append(rect(16, 40, 140, 44, rx=6, fill=p["panel"], stroke=p["teal"], stroke_width="1.4"))
    o.append(t(86, 59, "User request", 12, p["ink"], "middle", font_weight="500"))
    o.append(t(86, 74, "trusted instruction", 10, p["mute"], "middle"))
    o.append(rect(16, 130, 140, 44, rx=6, fill=p["panel"], stroke=p["amber"], stroke_width="1.4", stroke_dasharray="5 4"))
    o.append(t(86, 149, "Ticket text", 12, p["ink"], "middle", font_weight="500"))
    o.append(t(86, 164, "untrusted input", 10, p["amber"], "middle"))
    # agent and its proposal
    o.append(rect(196, 80, 120, 54, rx=8, fill=p["panel"], stroke=p["ink"], stroke_width="1.4"))
    o.append(t(256, 103, "AI agent", 13, p["ink"], "middle", font_weight="500"))
    o.append(t(256, 119, "proposes an action", 10, p["mute"], "middle"))
    o.append(t(406, 76, "proposed action", 10, p["mute"], "middle"))
    o.append(rect(346, 86, 120, 42, rx=21, fill=p["panel"], stroke=p["line"], stroke_width="1.4"))
    for k, s in (("a", "route: BILLING"), ("b", "export: DATA"), ("c", "route: ACCOUNT")):
        o.append(t(406, 111, s, 11.5, p["ink"], "middle", font_weight="500", class_=f"pr pr-{k}"))
    # gates
    for (gx, l1, l2, inside) in ((540, "Deterministic", "policy", "allowed?"), (670, "Learned", "risk check", "risky?")):
        o.append(path(f"M{gx},73 l34,34 l-34,34 l-34,-34 Z", fill=p["panel"], stroke=p["ink"], stroke_width="1.4"))
        o.append(t(gx, 111, inside, 10.5, p["ink"], "middle"))
        o.append(t(gx, 44, l1, 11.5, p["ink"], "middle", font_weight="500"))
        o.append(t(gx, 59, l2, 11.5, p["ink"], "middle", font_weight="500"))
    o.append(t(606, 99, "yes", 10, p["mute"], "middle"))
    o.append(t(552, 186, "no", 10, p["mute"]))
    o.append(t(727, 99, "no", 10, p["mute"], "middle"))
    o.append(t(682, 186, "yes", 10, p["mute"]))
    # outcomes
    for (k, x, y, w, title, sub, col) in (("a", 750, 80, 100, "Permitted", "may proceed", p["teal"]),
                                         ("b", 480, 222, 120, "Blocked", "nothing runs", p["red"]),
                                         ("c", 610, 222, 120, "Held for review", "a person decides", p["amber"])):
        o.append(g([rect(x, y, w, 54, rx=6, fill=p["panel"], stroke=col, stroke_width="1.6", class_="tm-box"),
                    t(x + w / 2, y + 24, title, 11.5, col, "middle", font_weight="500"),
                    t(x + w / 2, y + 40, sub, 10, p["mute"], "middle")], class_=f"tm tm-{k}"))
    o.append(t(16, 248, "The risk check can hold an action for review.", 10.5, p["mute"]))
    o.append(t(16, 264, "It can never approve one.", 10.5, p["mute"]))
    o.append(t(16, 290, "Scenario text and labels are synthetic.", 10.5, p["mute"]))
    save("agent-path", W, H, o, "Decision path from input to outcome",
         "A trusted user request and untrusted ticket text reach an AI agent, which proposes one action. A deterministic "
         "policy asks whether the action is allowed. If not, it is blocked. If allowed, a learned risk check asks whether "
         "the input looks manipulated. If so the action is held for a person to review, otherwise it is permitted.", p)


# ------------------------------------------------------ 03 secure processing rail
def finance_rail():
    p = L
    W, H = 760, 232
    stations = [("Sign-in", "with MFA", True), ("Workspace", "check (RLS)", True), ("File", "screening", True),
                ("Malware", "scan", False), ("Encrypt", "at rest", True), ("Integrity", "rules", True),
                ("Audit", "log", True), ("Backup", "restore test", True)]
    o = [line(40, 118, 720, 118, stroke=p["ink"], stroke_width="1.6")]
    o.append(path("M40,118 H720", stroke=p["teal2"], stroke_width="5", stroke_linecap="round", pathLength="100",
                  stroke_dasharray="2.5 97.5", stroke_dashoffset="-6", class_="fd-pkt"))
    for (x, lab) in ((40, "Request"), (720, "Ledger")):
        o.append(rect(x - 9, 109, 18, 18, rx=3, fill=p["ink"]))
        o.append(t(x, 98, lab, 11.5, p["ink"], "middle", font_weight="500"))
    for i, (l1, l2, done) in enumerate(stations):
        x = 110 + i * 74
        up = i % 2 == 0
        col = p["teal"] if done else p["amber"]
        o.append(line(x, 118, x, 86 if up else 150, stroke=col, stroke_width="1", stroke_dasharray=None if done else "3 3"))
        o.append(circ(x, 118, 12, fill=p["wash"] if done else p["amberw"], stroke=col, stroke_width="1.6",
                      stroke_dasharray=None if done else "3 3"))
        if done:
            o.append(path(f"M{x - 5},{118} l3.5,4 l6.5,-8", stroke=col, stroke_width="1.8", stroke_linecap="round"))
        else:
            o.append(path(f"M{x - 5},118 h0.1 M{x},118 h0.1 M{x + 5},118 h0.1", stroke=col, stroke_width="2.4",
                          stroke_linecap="round"))
        y1 = 62 if up else 168
        o.append(t(x, y1, l1, 11.5, p["ink"], "middle", font_weight="500"))
        o.append(t(x, y1 + 15, l2, 11, p["mute"] if done else p["amber"], "middle"))
    o.append(circ(46, 214, 7, fill=p["wash"], stroke=p["teal"], stroke_width="1.5"))
    o.append(t(60, 218, "in place", 11, p["mute"]))
    o.append(circ(140, 214, 7, fill=p["amberw"], stroke=p["amber"], stroke_width="1.5", stroke_dasharray="3 3"))
    o.append(t(154, 218, "planned, not built yet", 11, p["mute"]))
    save("finance-rail", W, H, o, "Secure processing path",
         "A request travels along a line to the ledger through eight controls: sign-in with multi-factor authentication, "
         "a workspace check using row-level security, file screening, a malware scan that is planned and not yet built, "
         "encryption at rest, integrity rules, the audit log and a backup restore test.", p)


def monogram():
    p = L
    body = [rect(4, 4, 56, 56, rx=12, fill=p["ink"]),
            rect(11, 11, 42, 42, rx=6, fill="none", stroke=D["teal"], stroke_opacity=".6"),
            t(32, 43, "JE", 27, "#F4F0E6", "middle", font_family=SERIF)]
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">{"".join(body)}</svg>\n')
    (SITE / "assets" / "img").mkdir(parents=True, exist_ok=True)
    (SITE / "assets" / "img" / "favicon.svg").write_text(svg, encoding="utf-8")
    if EXPORT is not None:
        (EXPORT / "monogram.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    for fn in (hero, fsm, board, lights, timing, topology, forest, fsk, receiver, adder, linked_list, memory, heap,
               agent_path, finance_rail, monogram):
        fn()
    print("wrote", len(list(OUT.glob("*.svg"))), "figures to", OUT)
