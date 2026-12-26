from collections import Counter
from datetime import date
from html.parser import HTMLParser
from html import escape
from pathlib import Path
from urllib.request import Request, urlopen
import json
import re

ROOT = Path(__file__).resolve().parents[1]
PROFILE = "https://github.com/rohith95-p"
API = "https://api.github.com/users/rohith95-p"
COLORS = ("#19253b", "#3c3670", "#7059ab", "#ad83e6", "#ead0ff")
LANG_COLORS = ("#c5a1fa", "#8fe0c0", "#eeb18e", "#9cbcf7", "#58627a")
ARTIFACT_REPOS = {"rohith95-p", "cachetools-bugfix-demo"}


class ContributionCalendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.days = {}
        self.counts = {}
        self.day_tooltip = None

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == "td" and "data-date" in values:
            self.days[values["id"]] = (values["data-date"], int(values["data-level"]))
        if tag == "tool-tip":
            self.day_tooltip = values.get("for")

    def handle_data(self, data):
        if self.day_tooltip in self.days:
            match = re.match(r"\s*(No|[\d,]+) contributions? on ", data)
            if match:
                count = match[1]
                self.counts[self.day_tooltip] = 0 if count == "No" else int(count.replace(",", ""))

    def handle_endtag(self, tag):
        if tag == "tool-tip":
            self.day_tooltip = None


def get_json(url):
    request = Request(url, headers={"User-Agent": "rohith95-p-public-portfolio",
                                    "Accept": "application/vnd.github+json"})
    with urlopen(request, timeout=20) as response:
        return json.load(response)


def language_breakdown(repositories):
    totals = Counter()
    for repository in repositories:
        if not repository["fork"] and repository["name"] not in ARTIFACT_REPOS:
            totals.update(get_json(repository["languages_url"]))
    parts = totals.most_common(4)
    remainder = totals.total() - sum(count for _, count in parts)
    if remainder:
        parts.append(("Other", remainder))
    return [(name, count / totals.total()) for name, count in parts]


def language_chart(parts):
    rings = []
    labels = []
    offset = 0
    for index, (name, share) in enumerate(parts):
        color = LANG_COLORS[index]
        y = 175 + 21 * index
        length = 100 * share
        rings.append(f'<circle cx="815" cy="212" r="38" fill="none" stroke="{color}" '
                     f'stroke-width="12" pathLength="100" stroke-dasharray="{length:.4f} 100" '
                     f'stroke-dashoffset="{-offset:.4f}" transform="rotate(-90 815 212)"/>')
        labels.append(f'<circle cx="562" cy="{y - 4}" r="4" fill="{color}"/>'
                      f'<text x="575" y="{y}">{escape(name)} {share:.0%}</text>')
        offset += length
    return "".join(rings + labels)


def contribution_trend(days):
    months = Counter()
    for day, count, _ in days:
        months[day[:7]] += count
    peak = max(1, *months.values())
    width = 428 / len(months)
    bars = []
    for index, (month, count) in enumerate(months.items()):
        height = max(2, 74 * count / peak)
        x = 53 + index * width
        bars.append(f'<rect x="{x:.1f}" y="{244 - height:.1f}" width="{width - 5:.1f}" '
                    f'height="{height:.1f}" rx="3" fill="#aa87e2"><title>{month}: {count}</title></rect>')
        if index % 3 == 0:
            label = date.fromisoformat(f"{month}-01").strftime("%b")
            bars.append(f'<text x="{x:.1f}" y="265" fill="#baaed1" '
                        f'font-family="monospace" font-size="10">{label}</text>')
    return "".join(bars)


def contribution_trail(cells):
    columns = {}
    for column, row, count in cells:
        columns.setdefault(column, {})[row] = count

    route = []
    previous = 3
    for column, rows in columns.items():
        entry = min(rows, key=lambda row: abs(row - previous))
        if route and entry != previous:
            step = 1 if entry > previous else -1
            route.extend((column - 1, row) for row in range(previous + step, entry + step, step))
        peak = max(rows.values())
        target = max(rows, key=rows.get) if peak else min(rows, key=lambda row: abs(row - 3))
        direction = 1 if target >= entry else -1
        route.extend((column, row) for row in range(entry, target + direction, direction))
        previous = target

    # Follow each column and double back along the same route to avoid a visible reset.
    route.extend(reversed(route[1:-1]))
    stops = []
    for index, (column, row) in enumerate(route):
        position = 100 * index / len(route)
        stops.append(f'{position:.4f}% {{transform:translate({38 + column * 16}px,'
                     f'{378 + row * 13}px);}}')
    column, row = route[0]
    stops.append(f'100% {{transform:translate({38 + column * 16}px,{378 + row * 13}px);}}')
    return "".join(stops)


def streaks(days):
    counts = [count for _, count, _ in days]
    run = longest = 0
    for count in counts:
        run = run + 1 if count else 0
        longest = max(longest, run)
    if counts[-1] == 0:
        counts.pop()
    current = 0
    for count in reversed(counts):
        if not count:
            break
        current += 1
    return current, longest


def read_calendar(query=""):
    calendar = ContributionCalendar()
    request = Request(f"{PROFILE.replace('github.com/', 'github.com/users/')}/contributions{query}",
                      headers={"User-Agent": "rohith95-p-public-portfolio"})
    with urlopen(request, timeout=30) as response:
        calendar.feed(response.read().decode())
    if not 360 <= len(calendar.days) <= 371 or calendar.days.keys() != calendar.counts.keys():
        raise RuntimeError(
            f"GitHub did not provide a complete contribution calendar "
            f"(days={len(calendar.days)}, counts={len(calendar.counts)})"
        )

    return sorted((day, calendar.counts[key], level)
                  for key, (day, level) in calendar.days.items())


def main():
    days = read_calendar()
    total = sum(count for _, count, _ in days)
    profile = get_json(API)
    repositories = get_json(f"{API}/repos?type=owner&per_page=100")
    joined_on = date.fromisoformat(profile["created_at"][:10])
    joined = joined_on.strftime("%d %b %Y").lstrip("0")
    metrics = [
        ("Followers", profile["followers"]),
        ("Public repositories", profile["public_repos"]),
        ("Stars earned", sum(repo["stargazers_count"] for repo in repositories)),
        ("Public forks", sum(repo["forks_count"] for repo in repositories)),
    ]
    badges = []
    for index, (label, value) in enumerate(metrics):
        x = 38 + 214 * index
        badges.append(f'<rect x="{x}" y="65" width="201" height="54" rx="9" fill="#192337"/>'
                      f'<text x="{x + 12}" y="96" fill="#c9b1ed" font-size="12">{label}</text>'
                      f'<text x="{x + 189}" y="98" fill="#f2ebff" font-size="22" text-anchor="end">{value:,}</text>')
    metrics_label = ", ".join(f"{label} {value}" for label, value in metrics)
    first_recent_day = date.fromisoformat(days[0][0])
    earlier_days = []
    for year in range(joined_on.year, first_recent_day.year + 1):
        if date(year, 1, 1) < first_recent_day and joined_on < first_recent_day:
            earlier_days.extend(row for row in read_calendar(f"?from={year}-01-01&to={year}-12-31")
                                if joined_on.isoformat() <= row[0] < days[0][0])
    current, longest = streaks(earlier_days + days)
    languages = language_breakdown(repositories)
    language_labels = ", ".join(f"{escape(name)} {share:.0%}" for name, share in languages)
    offset = (date.fromisoformat(days[0][0]).weekday() + 1) % 7
    squares = []
    markers = []
    cells = []
    for index, (day, count, level) in enumerate(days):
        week, weekday = divmod(index + offset, 7)
        cells.append((week, weekday, count))
        x = 38 + week * 16
        day_date = date.fromisoformat(day)
        if day_date.day == 1:
            markers.append(f'<text x="{x}" y="365">{day_date:%b}</text>')
        squares.append(f'<rect x="{x}" '
                       f'y="{378 + weekday*13}" width="12" height="9" rx="2" fill="{COLORS[level]}"/>')

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="920" height="510"
  viewBox="0 0 920 510" role="img" aria-labelledby="title desc">
  <title id="title">GitHub stats and activity</title>
  <desc id="desc">Joined {joined}. {metrics_label}. {total} contributions in the last year. Current streak {current} days. Longest streak since joining {longest} days. Top languages {language_labels}.</desc>
  <style>
    .trail {{animation: follow 17s steps(1, end) var(--lag) infinite;}}
    @keyframes follow {{{contribution_trail(cells)}}}
    @media (prefers-reduced-motion: reduce) {{.trail {{display: none;}}}}
  </style>
  <rect width="920" height="510" rx="16" fill="#101827"/>
  <text x="38" y="42" fill="#f2ebff" font-size="19" font-family="sans-serif"
    font-weight="700">GitHub stats and activity</text>
  <text x="883" y="42" text-anchor="end" fill="#c9b1ed" font-family="monospace"
    font-size="14">Joined {joined}</text>
  <g font-family="monospace">{"".join(badges)}</g>
  <rect x="38" y="130" width="469" height="154" rx="9" fill="#192337"/>
  <rect x="520" y="130" width="362" height="154" rx="9" fill="#192337"/>
  <g fill="#e5d3f8" font-family="system-ui,sans-serif" font-size="15" font-weight="650">
    <text x="53" y="153">Monthly contributions</text>
    <text x="539" y="153">Top languages in public projects</text>
  </g>
  {contribution_trend(days)}
  <g fill="#d0c4e6" font-family="monospace" font-size="12">{language_chart(languages)}</g>
  <g fill="#e5d3f8" font-family="monospace" font-size="13">
    <text x="38" y="317">{total:,} contributions in the last year</text>
    <text x="457" y="317" text-anchor="middle">Current streak: {current} days</text>
    <text x="883" y="317" text-anchor="end">Longest streak ever: {longest} days</text>
  </g>
  <g fill="#baaccd" font-family="monospace" font-size="11">{"".join(markers)}</g>
  {"".join(squares)}
  <g aria-hidden="true">
    <rect class="trail" style="--lag:-1.1s" width="12" height="9" rx="2" fill="#ac82e7" opacity=".24"/>
    <rect class="trail" style="--lag:-1.28s" width="12" height="9" rx="2" fill="#ac82e7" opacity=".44"/>
    <rect class="trail" style="--lag:-1.46s" width="12" height="9" rx="2" fill="#dfc2ff" opacity=".72"/>
    <rect class="trail" style="--lag:-1.64s" width="12" height="9" rx="2" fill="#8fe0c0"/>
  </g>
  <text x="38" y="490" fill="#baaccd" font-family="monospace"
    font-size="11">GitHub public activity · Refreshed daily</text>
  <text x="883" y="490" text-anchor="end" fill="#baaccd" font-family="monospace"
    font-size="11">Less activity → More activity</text>
</svg>
'''
    (ROOT / "assets" / "github-activity-trail.svg").write_text(svg, encoding="utf-8")
    print(f"Updated {len(days)} days with {total} total contributions")


if __name__ == "__main__":
    main()
