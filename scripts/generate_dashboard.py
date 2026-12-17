#!/usr/bin/env python3
"""
Generate the monochrome GitHub analytics dashboard as self-hosted SVG cards.

Why self-hosted?  Third-party stat services (github-readme-stats, streak-stats, ...)
run on shared free hosting, hit GitHub API rate limits and regularly show
"something went wrong".  This script runs inside your own GitHub Action with your
own token, so the cards are always served from your repository.

Data comes only from the GitHub GraphQL API.  Nothing is typed in by hand.

Usage
-----
  GITHUB_TOKEN=... python scripts/generate_dashboard.py --user paraskosambe-web
  python scripts/generate_dashboard.py --placeholder          # "waiting for first run" cards
  python scripts/generate_dashboard.py --demo --out /tmp/x    # synthetic data, preview only

Standard library only (no pip install needed).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import random
import sys
import urllib.error
import urllib.request
from collections import Counter, defaultdict
from html import escape
from pathlib import Path

API = "https://api.github.com/graphql"
FONT_SANS = "system-ui,-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
FONT_MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
W = 560  # every card is 560 units wide so they stack with identical width

# Black-to-white palette requested for the profile
THEMES = {
    "dark": dict(
        card="#111111", border="#292929", text="#F5F5F5", muted="#A0A0A0", dim="#666666",
        bar="#D3D3D3", track="#1C1C1C", heat=["#1C1C1C", "#292929", "#666666", "#A0A0A0", "#F5F5F5"],
    ),
    "light": dict(
        card="#FFFFFF", border="#D3D3D3", text="#111111", muted="#666666", dim="#A0A0A0",
        bar="#292929", track="#EDEDED", heat=["#EDEDED", "#D3D3D3", "#A0A0A0", "#666666", "#111111"],
    ),
}

QUERY = """
query($login:String!, $from:DateTime!, $to:DateTime!) {
  user(login:$login) {
    login
    name
    createdAt
    followers { totalCount }
    following { totalCount }
    pullRequests { totalCount }
    issues { totalCount }
    repositories(ownerAffiliation: OWNER, isFork: false, privacy: PUBLIC, first: 100,
                 orderBy: {field: PUSHED_AT, direction: DESC}) {
      totalCount
      nodes {
        name
        isArchived
        stargazerCount
        forkCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name } }
        }
      }
    }
    contributionsCollection(from: $from, to: $to) {
      totalCommitContributions
      totalIssueContributions
      totalPullRequestContributions
      totalPullRequestReviewContributions
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount weekday } }
      }
    }
  }
}
"""


# --------------------------------------------------------------------------- data
def fetch(user: str, token: str) -> dict:
    now = dt.datetime.now(dt.timezone.utc)
    variables = {
        "login": user,
        "from": (now - dt.timedelta(days=365)).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "to": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    req = urllib.request.Request(
        API,
        data=json.dumps({"query": QUERY, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "profile-dashboard-generator"},
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            payload = json.load(resp)
    except urllib.error.HTTPError as e:
        sys.exit(f"GitHub API returned HTTP {e.code}: {e.read().decode()[:300]}")
    if payload.get("errors"):
        sys.exit(f"GitHub GraphQL errors: {payload['errors']}")
    user_data = payload["data"]["user"]
    if not user_data:
        sys.exit(f"User '{user}' not found")
    return user_data


def demo_data() -> dict:
    """Synthetic data used ONLY for local previews (--demo). Never committed."""
    rnd = random.Random(7)
    today = dt.date.today()
    start = today - dt.timedelta(days=364)
    start -= dt.timedelta(days=(start.weekday() + 1) % 7)  # back to Sunday
    weeks, d = [], start
    while d <= today:
        days = []
        for _ in range(7):
            n = 0 if d > today else (rnd.choice([0, 0, 0, 1, 2, 3, 5, 8]) if rnd.random() < .55 else 0)
            days.append(dict(date=d.isoformat(), contributionCount=n, weekday=(d.weekday() + 1) % 7))
            d += dt.timedelta(days=1)
        weeks.append(dict(contributionDays=days))
    total = sum(x["contributionCount"] for w in weeks for x in w["contributionDays"])
    langs = [("Python", 520000), ("TypeScript", 310000), ("Jupyter Notebook", 190000),
             ("JavaScript", 90000), ("HTML", 40000), ("CSS", 22000), ("Shell", 5000)]
    return dict(
        login="demo-user", name="Demo", createdAt="2024-01-01T00:00:00Z",
        followers=dict(totalCount=0), following=dict(totalCount=0),
        pullRequests=dict(totalCount=0), issues=dict(totalCount=0),
        repositories=dict(totalCount=7, nodes=[
            dict(name="demo", isArchived=False, stargazerCount=0, forkCount=0,
                 languages=dict(edges=[dict(size=s, node=dict(name=n)) for n, s in langs]))]),
        contributionsCollection=dict(
            totalCommitContributions=int(total * .8), totalIssueContributions=0,
            totalPullRequestContributions=int(total * .05), totalPullRequestReviewContributions=0,
            restrictedContributionsCount=0,
            contributionCalendar=dict(totalContributions=total, weeks=weeks)),
    )


def analyse(u: dict) -> dict:
    cc = u["contributionsCollection"]
    cal = cc["contributionCalendar"]
    days = [x for w in cal["weeks"] for x in w["contributionDays"]]
    today = dt.date.today()
    days = [x for x in days if dt.date.fromisoformat(x["date"]) <= today]
    counts = [x["contributionCount"] for x in days]

    # streaks (limited to the 12-month window GitHub returns)
    longest = run = 0
    for c in counts:
        run = run + 1 if c > 0 else 0
        longest = max(longest, run)
    current = 0
    idx = len(counts) - 1
    if idx >= 0 and counts[idx] == 0:
        idx -= 1  # today may simply not have a contribution yet
    while idx >= 0 and counts[idx] > 0:
        current += 1
        idx -= 1

    active = sum(1 for c in counts if c > 0)
    by_weekday = Counter()
    by_month: dict[str, int] = defaultdict(int)
    for x in days:
        d = dt.date.fromisoformat(x["date"])
        by_weekday[(d.weekday() + 1) % 7] += x["contributionCount"]  # Sun=0
        by_month[d.strftime("%Y-%m")] += x["contributionCount"]
    months = sorted(by_month)[-12:]

    # languages by bytes across owned, public, non-fork, non-archived repos
    lang_bytes: Counter = Counter()
    repos = [r for r in u["repositories"]["nodes"] if not r["isArchived"]]
    for r in repos:
        for e in r["languages"]["edges"]:
            lang_bytes[e["node"]["name"]] += e["size"]
    total_bytes = sum(lang_bytes.values()) or 1

    return dict(
        user=u["login"],
        repos=u["repositories"]["totalCount"],
        stars=sum(r["stargazerCount"] for r in u["repositories"]["nodes"]),
        forks=sum(r["forkCount"] for r in u["repositories"]["nodes"]),
        followers=u["followers"]["totalCount"],
        following=u["following"]["totalCount"],
        prs_total=u["pullRequests"]["totalCount"],
        issues_total=u["issues"]["totalCount"],
        total=cal["totalContributions"],
        commits=cc["totalCommitContributions"],
        prs=cc["totalPullRequestContributions"],
        issues=cc["totalIssueContributions"],
        reviews=cc["totalPullRequestReviewContributions"],
        private=cc["restrictedContributionsCount"],
        weeks=cal["weeks"], days=days, current=current, longest=longest,
        active=active, window=len(counts),
        best_day=max(counts) if counts else 0,
        weekday=[by_weekday[i] for i in range(7)],
        months=[(m, by_month[m]) for m in months],
        langs=[(n, b / total_bytes * 100) for n, b in lang_bytes.most_common()],
        n_langs=len(lang_bytes),
        updated=dt.datetime.now(dt.timezone.utc).strftime("%d %b %Y, %H:%M UTC"),
    )


# ------------------------------------------------------------------------ drawing
def fmt(n: int) -> str:
    return f"{n:,}"


def svg_open(h: int, t: dict, label: str, css: str = "") -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" '
        f'role="img" aria-label="{escape(label)}">'
        f"<title>{escape(label)}</title>"
        f"<style>text{{font-family:{FONT_SANS}}}.m{{font-family:{FONT_MONO}}}"
        f".cap{{font-size:12px;letter-spacing:.14em;font-weight:600}}{css}"
        f"@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>"
        f'<rect x=".5" y=".5" width="{W - 1}" height="{h - 1}" rx="12" fill="{t["card"]}" stroke="{t["border"]}"/>'
    )


def caption(text: str, t: dict, right: str = "") -> str:
    out = f'<text class="cap" x="24" y="34" fill="{t["muted"]}">{escape(text.upper())}</text>'
    if right:
        out += f'<text x="{W - 24}" y="34" text-anchor="end" font-size="12" fill="{t["dim"]}">{escape(right)}</text>'
    return out


def card_overview(a: dict, t: dict) -> str:
    tiles = [
        ("Repositories", a["repos"]), ("Stars", a["stars"]), ("Followers", a["followers"]), ("Following", a["following"]),
        ("Contributions", a["total"]), ("Commits", a["commits"]), ("Pull requests", a["prs_total"]), ("Issues", a["issues_total"]),
    ]
    h = 216
    s = svg_open(h, t, "GitHub overview") + caption("GitHub overview", t, "public data")
    cw = (W - 48) / 4
    for i, (label, val) in enumerate(tiles):
        x = 24 + (i % 4) * cw
        y = 62 + (i // 4) * 62
        s += f'<text x="{x:.0f}" y="{y + 24}" font-size="30" font-weight="700" fill="{t["text"]}">{fmt(val)}</text>'
        s += f'<text x="{x:.0f}" y="{y + 44}" font-size="13" fill="{t["muted"]}">{label}</text>'
    s += (f'<text x="24" y="{h - 14}" font-size="11.5" fill="{t["dim"]}">'
          f'Contributions and commits cover the last 12 months. Updated {escape(a["updated"])}.</text>')
    return s + "</svg>"


def card_languages(a: dict, t: dict) -> str:
    top = a["langs"][:6]
    other = sum(p for _, p in a["langs"][6:])
    rows = top + ([("Other", other)] if other >= 0.5 else [])
    h = 70 + len(rows) * 36 + 30
    s = svg_open(h, t, "Most used languages",
                 ".grow{transform-box:fill-box;transform-origin:left;animation:g 1.1s ease-out both}"
                 "@keyframes g{from{transform:scaleX(0)}to{transform:scaleX(1)}}")
    s += caption("Most used languages", t, f"{a['n_langs']} languages")
    bar_x, bar_w = 168, W - 168 - 76
    for i, (name, pct) in enumerate(rows):
        y = 62 + i * 36
        s += f'<text x="24" y="{y + 14}" font-size="14" fill="{t["text"]}">{escape(name)}</text>'
        s += f'<rect x="{bar_x}" y="{y + 3}" width="{bar_w}" height="10" rx="5" fill="{t["track"]}"/>'
        s += (f'<rect class="grow" style="animation-delay:{i * .08:.2f}s" x="{bar_x}" y="{y + 3}" '
              f'width="{max(bar_w * pct / 100, 4):.1f}" height="10" rx="5" fill="{t["bar"] if i else t["text"]}"/>')
        s += f'<text class="m" x="{W - 24}" y="{y + 14}" text-anchor="end" font-size="13" fill="{t["muted"]}">{pct:.1f}%</text>'
    s += (f'<text x="24" y="{h - 14}" font-size="11.5" fill="{t["dim"]}">'
          f'By bytes of code in owned, non-fork, non-archived public repositories.</text>')
    return s + "</svg>"


def level(n: int, q: list[int]) -> int:
    if n <= 0:
        return 0
    return 1 + sum(n > x for x in q)


def card_heatmap(a: dict, t: dict) -> str:
    weeks = a["weeks"]
    nonzero = sorted(x["contributionCount"] for w in weeks for x in w["contributionDays"] if x["contributionCount"] > 0)
    q = [nonzero[int(len(nonzero) * p)] for p in (.25, .5, .75)] if nonzero else [1, 2, 3]
    cell, gap = 8, 2
    step = cell + gap
    grid_w = len(weeks) * step - gap
    x0 = (W - grid_w) / 2
    h = 62 + 7 * step + 96
    s = svg_open(h, t, "Contribution calendar",
                 ".c{animation:f .6s ease-out both}@keyframes f{from{opacity:0}to{opacity:1}}")
    s += caption("Contribution activity", t, f"{fmt(a['total'])} in the last year")
    for wi, w in enumerate(weeks):
        for x in w["contributionDays"]:
            d = dt.date.fromisoformat(x["date"])
            if d > dt.date.today():
                continue
            lv = level(x["contributionCount"], q)
            cx = x0 + wi * step
            cy = 52 + ((d.weekday() + 1) % 7) * step
            s += (f'<rect class="c" style="animation-delay:{wi * .012:.3f}s" x="{cx:.1f}" y="{cy}" '
                  f'width="{cell}" height="{cell}" rx="2" fill="{t["heat"][lv]}">'
                  f'<title>{x["contributionCount"]} on {x["date"]}</title></rect>')
    # legend
    ly = 52 + 7 * step + 8
    s += f'<text x="{x0:.0f}" y="{ly + 8}" font-size="11" fill="{t["dim"]}">Less</text>'
    for i, c in enumerate(t["heat"]):
        s += f'<rect x="{x0 + 30 + i * 12:.0f}" y="{ly}" width="9" height="9" rx="2" fill="{c}"/>'
    s += f'<text x="{x0 + 30 + 5 * 12 + 4:.0f}" y="{ly + 8}" font-size="11" fill="{t["dim"]}">More</text>'
    # streaks
    sy = ly + 38
    cols = [("Current streak", f'{a["current"]}', "days"), ("Longest streak", f'{a["longest"]}', "days, last 12 months"),
            ("Best day", f'{a["best_day"]}', "contributions")]
    cw = (W - 48) / 3
    for i, (lab, val, unit) in enumerate(cols):
        x = 24 + i * cw
        s += f'<text x="{x:.0f}" y="{sy}" font-size="26" font-weight="700" fill="{t["text"]}">{val}</text>'
        s += f'<text x="{x:.0f}" y="{sy + 18}" font-size="13" fill="{t["muted"]}">{lab}</text>'
        s += f'<text x="{x:.0f}" y="{sy + 33}" font-size="11" fill="{t["dim"]}">{unit}</text>'
    return s + "</svg>"


def card_activity(a: dict, t: dict) -> str:
    h = 440
    s = svg_open(h, t, "Activity breakdown", ".grow{transform-box:fill-box;transform-origin:left;animation:g 1.1s ease-out both}"
                 "@keyframes g{from{transform:scaleX(0)}to{transform:scaleX(1)}}"
                 ".up{transform-box:fill-box;transform-origin:bottom;animation:u .9s ease-out both}"
                 "@keyframes u{from{transform:scaleY(0)}to{transform:scaleY(1)}}")
    s += caption("Activity breakdown", t, "last 12 months")
    kinds = [("Commits", a["commits"]), ("Pull requests", a["prs"]), ("Code reviews", a["reviews"]), ("Issues", a["issues"])]
    mx = max(v for _, v in kinds) or 1
    bar_x, bar_w = 168, W - 168 - 76
    for i, (lab, v) in enumerate(kinds):
        y = 56 + i * 32
        s += f'<text x="24" y="{y + 14}" font-size="14" fill="{t["text"]}">{lab}</text>'
        s += f'<rect x="{bar_x}" y="{y + 3}" width="{bar_w}" height="10" rx="5" fill="{t["track"]}"/>'
        if v:
            s += (f'<rect class="grow" style="animation-delay:{i * .08:.2f}s" x="{bar_x}" y="{y + 3}" '
                  f'width="{max(bar_w * v / mx, 4):.1f}" height="10" rx="5" fill="{t["bar"]}"/>')
        s += f'<text class="m" x="{W - 24}" y="{y + 14}" text-anchor="end" font-size="13" fill="{t["muted"]}">{fmt(v)}</text>'
    # monthly
    top = 214
    s += f'<line x1="24" x2="{W - 24}" y1="{top - 30}" y2="{top - 30}" stroke="{t["border"]}"/>'
    s += f'<text class="cap" x="24" y="{top - 8}" fill="{t["muted"]}">CONTRIBUTIONS PER MONTH</text>'
    months = a["months"]
    mmax = max((v for _, v in months), default=0) or 1
    base, plot_h = top + 100, 80
    bw = (W - 48) / max(len(months), 1)
    for i, (m, v) in enumerate(months):
        bh = max(plot_h * v / mmax, 2 if v else 1)
        x = 24 + i * bw + 5
        s += (f'<rect class="up" style="animation-delay:{i * .05:.2f}s" x="{x:.1f}" y="{base - bh:.1f}" '
              f'width="{bw - 10:.1f}" height="{bh:.1f}" rx="3" fill="{t["bar"] if v else t["track"]}"><title>{v} in {m}</title></rect>')
        lab = dt.date.fromisoformat(m + "-01").strftime("%b")
        s += f'<text x="{x + (bw - 10) / 2:.1f}" y="{base + 18}" text-anchor="middle" font-size="11" fill="{t["dim"]}">{lab}</text>'
    s += f'<line x1="24" x2="{W - 24}" y1="{base}" y2="{base}" stroke="{t["border"]}"/>'
    # weekday
    wy = base + 52
    s += f'<line x1="24" x2="{W - 24}" y1="{wy - 24}" y2="{wy - 24}" stroke="{t["border"]}"/>'
    s += f'<text class="cap" x="24" y="{wy - 2}" fill="{t["muted"]}">BY WEEKDAY</text>'
    names = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
    wmax = max(a["weekday"]) or 1
    cw = (W - 48) / 7
    for i, v in enumerate(a["weekday"]):
        x = 24 + i * cw
        shade = t["heat"][1 + min(3, int(3 * v / wmax))] if v else t["heat"][0]
        s += f'<rect x="{x + 3:.1f}" y="{wy + 10}" width="{cw - 6:.1f}" height="26" rx="5" fill="{shade}"><title>{v}</title></rect>'
        s += f'<text x="{x + cw / 2:.1f}" y="{wy + 54}" text-anchor="middle" font-size="12" fill="{t["muted"]}">{names[i]}</text>'
    return s + "</svg>"


def card_insights(a: dict, t: dict) -> str:
    pct = round(100 * a["active"] / a["window"]) if a["window"] else 0
    per_active = round(a["total"] / a["active"], 1) if a["active"] else 0
    h = 168
    s = svg_open(h, t, "Consistency and diversity") + caption("Consistency and diversity", t)
    items = [
        ("Active days", f'{a["active"]}', f"of {a['window']} ({pct}%)"),
        ("Per active day", f"{per_active}", "contributions"),
        ("Languages", f'{a["n_langs"]}', "across public repos"),
        ("Public repos", f'{a["repos"]}', f"{a['forks']} forks received"),
    ]
    cw = (W - 48) / 4
    for i, (lab, val, sub) in enumerate(items):
        x = 24 + i * cw
        s += f'<text x="{x:.0f}" y="82" font-size="28" font-weight="700" fill="{t["text"]}">{val}</text>'
        s += f'<text x="{x:.0f}" y="102" font-size="13" fill="{t["muted"]}">{lab}</text>'
        s += f'<text x="{x:.0f}" y="118" font-size="11" fill="{t["dim"]}">{escape(sub)}</text>'
    s += (f'<text x="24" y="{h - 16}" font-size="11.5" fill="{t["dim"]}">'
          f'Private contributions counted: {fmt(a["private"])} (needs a token with read:user to be non-zero).</text>')
    return s + "</svg>"


def placeholder(name: str, t: dict, msg: str) -> str:
    h = 120
    s = svg_open(h, t, name) + caption(name, t)
    s += f'<text x="24" y="72" font-size="15" fill="{t["text"]}">Waiting for the first workflow run</text>'
    s += f'<text x="24" y="96" font-size="12.5" fill="{t["muted"]}">{escape(msg)}</text>'
    return s + "</svg>"


CARDS = {
    "overview": card_overview,
    "languages": card_languages,
    "activity-calendar": card_heatmap,
    "activity-breakdown": card_activity,
    "insights": card_insights,
}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--user", default=os.environ.get("GITHUB_USER") or os.environ.get("GITHUB_REPOSITORY_OWNER"))
    ap.add_argument("--out", default=str(Path(__file__).resolve().parent.parent / "assets" / "generated"))
    ap.add_argument("--placeholder", action="store_true")
    ap.add_argument("--demo", action="store_true", help="synthetic data, local preview only")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    if args.placeholder:
        msg = "Run the 'Generate GitHub Analytics' workflow once (Actions tab)."
        for name in CARDS:
            for theme, t in THEMES.items():
                (out / f"{name}-{theme}.svg").write_text(placeholder(name.replace("-", " "), t, msg), encoding="utf-8")
        print(f"placeholders written to {out}")
        return

    if args.demo:
        data = demo_data()
    else:
        token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
        if not token or not args.user:
            sys.exit("Set GITHUB_TOKEN and pass --user (or run inside GitHub Actions).")
        data = fetch(args.user, token)

    a = analyse(data)
    for name, fn in CARDS.items():
        for theme, t in THEMES.items():
            (out / f"{name}-{theme}.svg").write_text(fn(a, t), encoding="utf-8")
    (out / "stats.json").write_text(json.dumps(
        {k: v for k, v in a.items() if k not in ("weeks", "days")}, indent=2), encoding="utf-8")
    print(f"wrote {len(CARDS) * 2} cards for {a['user']} to {out}")


if __name__ == "__main__":
    main()
