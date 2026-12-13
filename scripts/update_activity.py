from datetime import date, datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request, urlopen
import json
import re

ROOT = Path(__file__).resolve().parents[1]
PROFILE = "https://github.com/rohith95-p"
COLORS = ("#19253b", "#3c3670", "#7059ab", "#ad83e6", "#ead0ff")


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
    updated = datetime.now(timezone.utc).date().isoformat()
    (ROOT / "docs" / "activity.json").write_text(
        json.dumps({"updated": updated, "days": days}, separators=(",", ":")) + "\n",
        encoding="utf-8")
    offset = (date.fromisoformat(days[0][0]).weekday() + 1) % 7
    squares = []
    for index, (day, _, level) in enumerate(days):
        week, weekday = divmod(index + offset, 7)
        squares.append(f'<rect x="{38 + week*16}" y="{75 + weekday*13}" '
                       f'width="12" height="9" rx="2" fill="{COLORS[level]}"/>')

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="920" height="202"
  viewBox="0 0 920 202" role="img" aria-labelledby="title desc">
  <title id="title">GitHub contributions</title>
  <desc id="desc">{total} contributions displayed on GitHub from {days[0][0]} to {days[-1][0]}.</desc>
  <rect width="920" height="202" rx="16" fill="#101827"/>
  <text x="38" y="42" fill="#f2ebff" font-size="19" font-family="sans-serif"
    font-weight="700">GitHub contributions</text>
  <text x="883" y="42" text-anchor="end" fill="#c9b1ed" font-family="monospace"
    font-size="14">{total:,} contributions</text>
  {"".join(squares)}
  <text x="38" y="183" fill="#baaccd" font-family="monospace" font-size="11">{days[0][0]}</text>
  <text x="883" y="183" text-anchor="end" fill="#baaccd" font-family="monospace"
    font-size="11">{days[-1][0]}  /  More activity → brighter</text>
</svg>
'''
    (ROOT / "assets" / "activity.svg").write_text(svg, encoding="utf-8")
    print(f"Updated {len(days)} days with {total} total contributions")


if __name__ == "__main__":
    main()
