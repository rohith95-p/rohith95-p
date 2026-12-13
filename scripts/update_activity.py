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


def language_summary():
    totals = Counter()
    repositories = get_json(f"{API}/repos?type=owner&per_page=100")
    for repository in repositories:
        if not repository["fork"] and repository["name"] not in ARTIFACT_REPOS:
            totals.update(get_json(repository["languages_url"]))
    size = totals.total()
    return "  ·  ".join(f"{name} {count / size:.0%}" for name, count in totals.most_common(4))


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


def main():
    calendar = ContributionCalendar()
    request = Request(f"{PROFILE.replace('github.com/', 'github.com/users/')}/contributions",
                      headers={"User-Agent": "rohith95-p-public-portfolio"})
    with urlopen(request, timeout=30) as response:
        calendar.feed(response.read().decode())
    if not 360 <= len(calendar.days) <= 370 or calendar.days.keys() != calendar.counts.keys():
        raise RuntimeError("GitHub did not provide a complete contribution calendar")

    days = sorted((day, calendar.counts[key], level)
                  for key, (day, level) in calendar.days.items())
    total = sum(count for _, count, _ in days)
    joined = date.fromisoformat(get_json(API)["created_at"][:10]).strftime("%b %Y")
    current, longest = streaks(days)
    languages = escape(language_summary())
    offset = (date.fromisoformat(days[0][0]).weekday() + 1) % 7
    squares = []
    markers = []
    for index, (day, _, level) in enumerate(days):
        week, weekday = divmod(index + offset, 7)
        x = 38 + week * 16
        day_date = date.fromisoformat(day)
        if day_date.day == 1:
            markers.append(f'<text x="{x}" y="119">{day_date:%b}</text>')
        squares.append(f'<rect class="cell" style="--delay:{week * 58}ms" x="{x}" '
                       f'y="{132 + weekday*13}" width="12" height="9" rx="2" fill="{COLORS[level]}"/>')

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="920" height="300"
  viewBox="0 0 920 300" role="img" aria-labelledby="title desc">
  <title id="title">GitHub contributions</title>
  <desc id="desc">Joined {joined}. {total} contributions in the last year. Current streak {current} days. Longest streak this year {longest} days. Top languages {languages}.</desc>
  <style>
    .cell {{animation: sweep 10s ease var(--delay) infinite;}}
    @keyframes sweep {{0%, 100% {{opacity: .72;}} 7%, 80% {{opacity: 1;}}}}
    @media (prefers-reduced-motion: reduce) {{.cell {{animation: none;}}}}
  </style>
  <rect width="920" height="300" rx="16" fill="#101827"/>
  <text x="38" y="42" fill="#f2ebff" font-size="19" font-family="sans-serif"
    font-weight="700">GitHub activity</text>
  <text x="883" y="42" text-anchor="end" fill="#c9b1ed" font-family="monospace"
    font-size="14">Joined {joined}</text>
  <g fill="#e5d3f8" font-family="monospace" font-size="13">
    <text x="38" y="79">{total:,} contributions in the last year</text>
    <text x="457" y="79" text-anchor="middle">Current streak: {current} days</text>
    <text x="883" y="79" text-anchor="end">Longest streak: {longest} days</text>
  </g>
  <g fill="#baaccd" font-family="monospace" font-size="11">{"".join(markers)}</g>
  {"".join(squares)}
  <text x="38" y="247" fill="#eddcff" font-family="sans-serif" font-size="15"
    font-weight="700">Most-used languages in public projects</text>
  <text x="38" y="273" fill="#c9b1ed" font-family="monospace" font-size="13">{languages}</text>
  <text x="883" y="273" text-anchor="end" fill="#baaccd" font-family="monospace"
    font-size="11">Last 12 months for activity and streaks</text>
</svg>
'''
    (ROOT / "assets" / "activity.svg").write_text(svg, encoding="utf-8")
    print(f"Updated {len(days)} days with {total} total contributions")


if __name__ == "__main__":
    main()
