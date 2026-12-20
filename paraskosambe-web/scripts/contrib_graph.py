#!/usr/bin/env python3
"""Builds assets/contrib-graph.svg from your public GitHub contributions (no third-party service).
Run by .github/workflows/contrib-graph.yml with GITHUB_TOKEN. Locally: GITHUB_TOKEN=... python scripts/contrib_graph.py <user>
`--placeholder` writes an empty graph (used for the first commit, before the workflow has run)."""
import os, sys, json, math, datetime, pathlib, urllib.request

OUT = pathlib.Path(__file__).resolve().parent.parent / "assets" / "contrib-graph.svg"
BG, GRID, PAPER, AMBER, CYAN, GRAPH = "#0F2433", "#1B3A52", "#EDEBE4", "#F4B04A", "#7FD3E0", "#8FA3B3"
SERIF = "Georgia, 'Times New Roman', serif"
SANS = "'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, 'SF Mono', Menlo, Consolas, monospace"
DAYS = 90

QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{date contributionCount}}}}}}"""


def fetch(user, token):
    req = urllib.request.Request("https://api.github.com/graphql",
                                 data=json.dumps({"query": QUERY, "variables": {"login": user}}).encode(),
                                 headers={"Authorization": "Bearer " + token, "Content-Type": "application/json", "User-Agent": "contrib-graph"})
    data = json.load(urllib.request.urlopen(req, timeout=30))
    if "errors" in data or not data.get("data", {}).get("user"):
        raise SystemExit("GitHub API error: " + json.dumps(data)[:400])
    cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    days = sorted((d["date"], d["contributionCount"]) for w in cal["weeks"] for d in w["contributionDays"])
    today = datetime.date.today().isoformat()
    return [d for d in days if d[0] <= today], cal["totalContributions"]


def render(days, total, user, placeholder=False):
    days = days[-DAYS:]
    n = len(days)
    W, H, L, R, T, B = 1200, 330, 76, 1150, 84, 268
    ymax = max(4, math.ceil(max(c for _, c in days) / 4) * 4)
    xs = [L + i * (R - L) / (n - 1) for i in range(n)]
    ys = [B - c / ymax * (B - T) for _, c in days]
    line = "M" + " L".join("%.1f %.1f" % p for p in zip(xs, ys))
    area = line + " L%.1f %d L%.1f %d Z" % (xs[-1], B, xs[0], B)
    grid = "".join('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f"/><text x="%d" y="%.1f" text-anchor="end">%d</text>'
                   % (L, B - k * (B - T) / 4, R, B - k * (B - T) / 4, L - 12, B - k * (B - T) / 4 + 4, k * ymax // 4) for k in range(5))
    ticks = list(range(0, n, 15)) + ([n - 1] if (n - 1) % 15 > 4 else [])
    xl = "".join('<text x="%.1f" y="%d" text-anchor="middle">%s</text>'
                 % (xs[i], B + 26, datetime.date.fromisoformat(days[i][0]).strftime("%b %-d")) for i in ticks)
    pts = "".join('<circle cx="%.1f" cy="%.1f" r="3.5"/>' % (x, y) for x, y, (_, c) in zip(xs, ys, days) if c > 0)
    title = "Contributions, last %d days" % n
    right = "Run the “Update contribution graph” workflow once to fill this in" if placeholder else "%d in the last year" % total
    svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{title} for {user}">
<defs><pattern id="g" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="{GRID}"/></pattern></defs>
<style>
@media (prefers-reduced-motion: no-preference){{
.ln{{animation:ln 12s ease-in-out infinite}}.ar{{animation:ar 12s ease-out infinite}}.pt{{animation:pt 12s ease-out infinite}}}}
@keyframes ln{{0%{{stroke-dashoffset:1;opacity:1}}30%,88%{{stroke-dashoffset:0;opacity:1}}95%{{stroke-dashoffset:0;opacity:0}}95.1%,100%{{stroke-dashoffset:1;opacity:0}}}}
@keyframes ar{{0%,22%{{opacity:0}}34%,88%{{opacity:.16}}95%,100%{{opacity:0}}}}
@keyframes pt{{0%,28%{{opacity:0}}38%,88%{{opacity:1}}95%,100%{{opacity:0}}}}
</style>
<rect width="{W}" height="{H}" fill="{BG}"/><rect width="{W}" height="{H}" fill="url(#g)" opacity=".7"/>
<rect x="16" y="16" width="{W-32}" height="{H-32}" fill="none" stroke="{PAPER}" stroke-opacity=".22"/>
<text x="{L}" y="52" font-family="{SERIF}" font-size="26" font-weight="700" fill="{PAPER}">{title}</text>
<text x="{R}" y="52" text-anchor="end" font-family="{SANS}" font-size="15" fill="{AMBER}">{right}</text>
<g stroke="{GRAPH}" stroke-opacity=".45" stroke-width="1" font-family="{MONO}" font-size="12" fill="{GRAPH}">{grid}</g>
<g font-family="{MONO}" font-size="12" fill="{GRAPH}">{xl}</g>
<path class="ar" d="{area}" fill="{AMBER}" opacity=".16"/>
<path class="ln" d="{line}" pathLength="1" fill="none" stroke="{AMBER}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round" stroke-dasharray="1" stroke-dashoffset="0"/>
<g class="pt" fill="{CYAN}">{pts}</g>
</svg>'''
    OUT.write_text(svg, encoding="utf-8")
    print("wrote", OUT, "(%d days, max %d)" % (n, max(c for _, c in days)))


if __name__ == "__main__":
    user = next((a for a in sys.argv[1:] if not a.startswith("--")), os.environ.get("GITHUB_REPOSITORY_OWNER", "paraskosambe-web"))
    if "--placeholder" in sys.argv:
        today = datetime.date.today()
        render([((today - datetime.timedelta(days=DAYS - 1 - i)).isoformat(), 0) for i in range(DAYS)], 0, user, placeholder=True)
    elif "--demo" in sys.argv:  # fake data, only for checking the look
        import random
        r = random.Random(4); today = datetime.date.today()
        render([((today - datetime.timedelta(days=DAYS - 1 - i)).isoformat(), max(0, int(r.gauss(3, 3)))) for i in range(DAYS)], 412, user)
    else:
        token = os.environ.get("GITHUB_TOKEN") or sys.exit("Set GITHUB_TOKEN")
        d, t = fetch(user, token)
        render(d, t, user)
