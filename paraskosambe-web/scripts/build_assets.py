#!/usr/bin/env python3
"""Generates the animated SVGs in ../assets. Edit the text below, run `python scripts/build_assets.py`, commit."""
import random, math, pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "assets"
OUT.mkdir(exist_ok=True)

BG, GRID, PAPER = "#0F2433", "#1B3A52", "#EDEBE4"
AMBER, CYAN, GRAPH, SOFT = "#F4B04A", "#7FD3E0", "#8FA3B3", "#C6D0D8"
SERIF = "Georgia, 'Times New Roman', serif"
SANS = "'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, 'SF Mono', Menlo, Consolas, monospace"
T = 14.0  # hero loop length in seconds


def pct(t):
    return round(t / T * 100, 2)


def write(name, svg):
    (OUT / name).write_text(svg, encoding="utf-8")
    print("wrote", name)


# ---------------------------------------------------------------- hero
def hero():
    rnd = random.Random(11)
    x0, y0, x1, y1 = 720, 350, 1110, 110
    line_y = lambda x: y0 + (x - x0) * (y1 - y0) / (x1 - x0)
    pts = []
    for i in range(30):
        x = 735 + (1095 - 735) * i / 29 + rnd.uniform(-6, 6)
        y = max(85, min(368, line_y(x) + rnd.gauss(0, 24)))
        pts.append((round(x, 1), round(y, 1)))

    css = ["@media (prefers-reduced-motion: no-preference){",
           ".p{animation-duration:14s;animation-iteration-count:infinite;animation-timing-function:ease-out;transform-box:fill-box;transform-origin:center}"]
    kf = []
    for i in range(len(pts)):
        ta = 0.5 + i * 0.085
        css.append(".p%d{animation-name:p%d}" % (i, i))
        kf.append("@keyframes p%d{0%%,%s%%{opacity:0;transform:scale(.2)}%s%%,%s%%{opacity:1;transform:scale(1)}%s%%,100%%{opacity:0}}"
                  % (i, pct(ta), pct(ta + 0.5), pct(12.6), pct(13.4)))
    # fit line + name underline + residuals
    css.append(".fit{stroke-dasharray:470;animation:fit 14s linear infinite}")
    kf.append("@keyframes fit{0%%,%s%%{stroke-dashoffset:470;opacity:1}%s%%,%s%%{stroke-dashoffset:0;opacity:1}%s%%{stroke-dashoffset:0;opacity:0}%s%%,100%%{stroke-dashoffset:470;opacity:0}}"
              % (pct(3.6), pct(5.6), pct(12.6), pct(13.4), pct(13.45)))
    css.append(".ul{stroke-dasharray:640;animation:ul 14s ease-in-out infinite}")
    kf.append("@keyframes ul{0%%,%s%%{stroke-dashoffset:640;opacity:1}%s%%,%s%%{stroke-dashoffset:0;opacity:1}%s%%{stroke-dashoffset:0;opacity:0}%s%%,100%%{stroke-dashoffset:640;opacity:0}}"
              % (pct(0.3), pct(1.9), pct(12.6), pct(13.4), pct(13.45)))
    css.append(".res{animation:res 14s ease-out infinite}")
    kf.append("@keyframes res{0%%,%s%%{opacity:0}%s%%,%s%%{opacity:.6}%s%%,100%%{opacity:0}}" % (pct(6.2), pct(7.0), pct(12.6), pct(13.4)))
    css.append("}")
    style = "".join(css) + "".join(kf)

    roles = ["Aspiring Data Scientist", "Data Analytics", "AI/ML and Generative AI", "Full-stack development"]
    cw, rx = 14.4, 104
    role_svg, defs = [], []
    for k, r in enumerate(roles):
        tl = round(len(r) * cw, 1)
        t0 = 4 * k
        kt = [0, t0 / 16, (t0 + 1.4) / 16, (t0 + 3.5) / 16, (t0 + 3.8) / 16, 1]
        kt = ";".join(str(round(v, 4)) for v in kt)
        defs.append('<clipPath id="c%d"><rect x="%d" y="352" height="42" width="0">'
                    '<animate attributeName="width" dur="16s" repeatCount="indefinite" values="0;0;%s;%s;0;0" keyTimes="%s"/></rect></clipPath>'
                    % (k, rx, tl + 6, tl + 6, kt))
        role_svg.append('<text x="%d" y="380" font-family="%s" font-size="24" fill="%s" textLength="%s" lengthAdjust="spacing" clip-path="url(#c%d)">%s</text>'
                        % (rx, MONO, CYAN, tl, k, r))
        role_svg.append('<rect y="358" width="3" height="28" fill="%s" opacity="0" x="%d"><animate attributeName="x" dur="16s" repeatCount="indefinite" values="%d;%d;%s;%s;%d;%d" keyTimes="%s"/>'
                        '<animate attributeName="opacity" dur="16s" repeatCount="indefinite" values="0;0;1;1;0;0" keyTimes="%s"/></rect>'
                        % (AMBER, rx, rx, rx, rx + tl, rx + tl, rx, rx, kt, kt))

    pts_svg = "".join('<circle class="p p%d" cx="%s" cy="%s" r="5.5" fill="%s"/>' % (i, x, y, CYAN) for i, (x, y) in enumerate(pts))
    res_svg = "".join('<line x1="%s" y1="%s" x2="%s" y2="%s"/>' % (x, y, x, round(line_y(x), 1)) for x, y in pts)
    ticks = "".join('<line x1="%d" y1="380" x2="%d" y2="386"/>' % (x, x) for x in range(750, 1131, 43))
    ticks += "".join('<line x1="694" y1="%d" x2="700" y2="%d"/>' % (y, y) for y in range(100, 381, 40))

    svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 480" width="1200" height="480" role="img" aria-labelledby="t d">
<title id="t">Paras Kosambe</title>
<desc id="d">Animated blueprint: scatter points settle and a regression line is drawn beside the name Paras Kosambe, aspiring data scientist from Mumbai.</desc>
<defs>
<pattern id="g" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="{GRID}" stroke-width="1"/></pattern>
{"".join(defs)}
</defs>
<style>{style}</style>
<rect width="1200" height="480" fill="{BG}"/>
<rect width="1200" height="480" fill="url(#g)" opacity=".7"/>
<rect x="16" y="16" width="1168" height="448" fill="none" stroke="{PAPER}" stroke-opacity=".22"/>

<text x="64" y="112" font-family="{SERIF}" font-style="italic" font-size="26" fill="{GRAPH}">Hi, I'm</text>
<text x="64" y="206" font-family="{SERIF}" font-size="74" font-weight="700" fill="{PAPER}" textLength="535" lengthAdjust="spacingAndGlyphs">Paras Kosambe</text>
<path class="ul" d="M64 230 C180 221 300 236 420 227 S540 230 600 223" fill="none" stroke="{AMBER}" stroke-width="4" stroke-linecap="round"/>
<text x="64" y="282" font-family="{SANS}" font-size="21" fill="{SOFT}">I build data-driven systems, intelligent applications</text>
<text x="64" y="312" font-family="{SANS}" font-size="21" fill="{SOFT}">and scalable digital experiences.</text>
<text x="64" y="380" font-family="{MONO}" font-size="24" fill="{AMBER}">&gt;_</text>
{"".join(role_svg)}

<line x1="64" y1="420" x2="1136" y2="420" stroke="{PAPER}" stroke-opacity=".25"/>
<text x="64" y="446" font-family="{MONO}" font-size="14" fill="{GRAPH}">19°04′N 72°52′E  Mumbai, India</text>
<text x="1136" y="446" text-anchor="end" font-family="{SANS}" font-size="15" fill="{AMBER}">Final-year B.Sc. Computer Science. Open to data science, analytics and AI/ML roles.</text>

<g stroke="{GRAPH}" stroke-width="1.5" fill="none"><path d="M700 70V380H1130"/>{ticks}</g>
<text x="692" y="62" text-anchor="end" font-family="{MONO}" font-size="13" fill="{GRAPH}">target</text>
<text x="1130" y="404" text-anchor="end" font-family="{MONO}" font-size="13" fill="{GRAPH}">features</text>
<g class="res" stroke="{AMBER}" stroke-width="1" stroke-dasharray="3 3" opacity=".6">{res_svg}</g>
{pts_svg}
<line class="fit" x1="{x0}" y1="{y0}" x2="{x1}" y2="{y1}" stroke="{AMBER}" stroke-width="3.5" stroke-linecap="round"/>
<circle r="7" fill="{AMBER}" opacity="0"><animateMotion dur="14s" repeatCount="indefinite" path="M{x0},{y0} L{x1},{y1}" keyPoints="0;0;1;1" keyTimes="0;0.4;0.65;1" calcMode="linear"/>
<animate attributeName="opacity" dur="14s" repeatCount="indefinite" values="0;0;1;1;0;0" keyTimes="0;0.4;0.41;0.9;0.957;1"/></circle>
</svg>'''
    write("hero.svg", svg)


# ---------------------------------------------------------------- divider
def divider():
    ticks = "".join('<line x1="%d" y1="%d" x2="%d" y2="20"/>' % (x, 14 if (x // 24) % 5 else 8, x) for x in range(0, 1201, 24))
    svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 28" width="1200" height="28" role="presentation">
<g stroke="#5F8FA8" stroke-width="1.2" opacity=".8"><line x1="0" y1="20" x2="1200" y2="20"/>{ticks}</g>
<circle r="4.5" fill="{AMBER}"><animateMotion dur="7s" repeatCount="indefinite" path="M0,20 L1200,20" calcMode="spline" keyTimes="0;1" keySplines=".45 0 .55 1"/></circle>
</svg>'''
    write("divider.svg", svg)


# ---------------------------------------------------------------- cards
# Each project card is a joined row of three images: content (600) + live panel (120) + source panel (120) = 840px.
CH = 216


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;")


def frame(W, H, extra=""):
    return (f'<defs><pattern id="g" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="{GRID}"/></pattern></defs>'
            f'<rect width="{W}" height="{H}" fill="{BG}"/><rect width="{W}" height="{H}" fill="url(#g)" opacity=".55"/>'
            f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" fill="none" stroke="{PAPER}" stroke-opacity=".28"/>{extra}')


def card(name, tag, title, desc, stack, badge):
    W, H = 600, CH
    per = 2 * (W + H)
    chips, x = [], 28
    for s_ in stack:
        w = round(len(s_) * 8.3 + 24)
        chips.append('<rect x="%d" y="%d" width="%d" height="26" rx="13" fill="none" stroke="%s" stroke-opacity=".6"/>'
                     '<text x="%s" y="%d" text-anchor="middle" font-family="%s" font-size="13" fill="%s">%s</text>'
                     % (x, H - 42, w, CYAN, x + w / 2, H - 24, SANS, PAPER, esc(s_)))
        x += w + 10
    lines = "".join('<text x="28" y="%d" font-family="%s" font-size="14" fill="%s">%s</text>' % (100 + 20 * i, SANS, SOFT, esc(d)) for i, d in enumerate(desc))
    badge_svg = '<text x="%d" y="34" text-anchor="end" font-family="%s" font-size="13" fill="%s">%s</text>' % (W - 28, SANS, AMBER, esc(badge)) if badge else ""
    svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{esc(title)}">
<style>@media (prefers-reduced-motion: no-preference){{.run{{animation:run 10s linear infinite}}}}@keyframes run{{to{{stroke-dashoffset:-{per}}}}}</style>
{frame(W, H)}
<rect class="run" x="1" y="1" width="{W-2}" height="{H-2}" fill="none" stroke="{AMBER}" stroke-width="2" stroke-dasharray="90 {per-90}"/>
<text x="28" y="34" font-family="{SANS}" font-size="14" fill="{CYAN}">{esc(tag)}</text>{badge_svg}
<text x="28" y="72" font-family="{SERIF}" font-size="24" font-weight="700" fill="{PAPER}">{esc(title)}</text>
{lines}{"".join(chips)}
</svg>'''
    write(name + ".svg", svg)


def buttons():
    W, H = 120, CH
    live = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Open live demo">
{frame(W, H)}
<circle cx="60" cy="92" r="7" fill="none" stroke="{CYAN}" stroke-width="2"><animate attributeName="r" values="7;26" dur="2.4s" repeatCount="indefinite"/><animate attributeName="opacity" values=".9;0" dur="2.4s" repeatCount="indefinite"/></circle>
<circle cx="60" cy="92" r="7" fill="{CYAN}"/>
<text x="60" y="140" text-anchor="middle" font-family="{SANS}" font-size="15" font-weight="600" fill="{PAPER}">Live demo</text>
<line x1="34" y1="152" x2="86" y2="152" stroke="{AMBER}" stroke-width="2"/>
</svg>'''
    src = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Open source code on GitHub">
{frame(W, H)}
<text x="60" y="100" text-anchor="middle" font-family="{MONO}" font-size="28" font-weight="700" fill="{AMBER}">&lt;/&gt;<animate attributeName="opacity" values="1;.45;1" dur="2.4s" repeatCount="indefinite"/></text>
<text x="60" y="140" text-anchor="middle" font-family="{SANS}" font-size="15" font-weight="600" fill="{PAPER}">Source</text>
<line x1="34" y1="152" x2="86" y2="152" stroke="{AMBER}" stroke-width="2"/>
</svg>'''
    write("btn-live.svg", live)
    write("btn-source.svg", src)


# ---------------------------------------------------------------- footer
def footer():
    def wave(amp, phase, per=300):
        d = "M%d 0" % -per
        pts = []
        for x in range(-per, 1200 + 2 * per + 1, 10):
            pts.append("L%d %.1f" % (x, amp * math.sin((x / per) * 2 * math.pi + phase)))
        return "M%d %.1f " % (-per, amp * math.sin(-2 * math.pi + phase)) + " ".join(pts)
    svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 170" width="1200" height="170" role="img" aria-label="Let's build something meaningful.">
<defs><pattern id="g" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="{GRID}"/></pattern></defs>
<rect width="1200" height="170" fill="{BG}"/><rect width="1200" height="170" fill="url(#g)" opacity=".7"/>
<text x="600" y="62" text-anchor="middle" font-family="{SERIF}" font-size="36" font-weight="700" fill="{PAPER}">Let's build something meaningful.</text>
<text x="600" y="92" text-anchor="middle" font-family="{MONO}" font-size="16" fill="{AMBER}">paras-kosambe.vercel.app</text>
<g transform="translate(0 134)" fill="none" stroke-linecap="round">
<path d="{wave(10, 0)}" stroke="{CYAN}" stroke-opacity=".55" stroke-width="2"><animateTransform attributeName="transform" type="translate" from="0 0" to="300 0" dur="9s" repeatCount="indefinite"/></path>
<path d="{wave(7, 1.6)}" stroke="{AMBER}" stroke-width="2.5"><animateTransform attributeName="transform" type="translate" from="0 0" to="300 0" dur="6s" repeatCount="indefinite"/></path>
</g></svg>'''
    write("footer.svg", svg)


hero(); divider(); footer(); buttons()
card("card-novaforge", "Data analytics", "NovaForge: Flame in Freefall",
     ["Turns NASA's combustion and fire-safety research into something",
      "you can search, compare and explore across fuels, conditions,",
      "hardware and safety goals. An educational research tool,",
      "not a certified safety system."],
     ["Next.js", "TypeScript", "React", "Tailwind", "Node.js"], "NASA Space Apps 2026, Galactic Problem Solver")
card("card-parasarts", "Full-stack", "Paras Arts: Portfolio and Sketch Orders",
     ["A digital art portfolio and custom sketch ordering platform, with an",
      "admin dashboard to manage orders and content."],
     ["React", "TypeScript", "Vite"], "")
card("card-agent", "AI / ML", "Paras Arts AI Data Agent",
     ["Ask questions about Paras Arts business data in plain English.",
      "A controlled, tool-based agent analyses what is stored in MongoDB."],
     ["Python", "Google Gemini", "FastAPI", "MongoDB"], "")
