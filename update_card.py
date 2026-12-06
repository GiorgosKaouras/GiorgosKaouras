import json
import os
import re
import urllib.request

USERNAME = "GiorgosKaouras"
TOKEN = os.environ["GITHUB_TOKEN"]

query = """
query($userName: String!) {
  user(login: $userName) {
    repositories(privacy: PUBLIC) {
      totalCount
    }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            contributionCount
          }
        }
      }
    }
  }
}
"""

req = urllib.request.Request(
    "https://api.github.com/graphql",
    data=json.dumps({"query": query, "variables": {"userName": USERNAME}}).encode("utf-8"),
    headers={
        "Authorization": f"Bearer {TOKEN}",
        "Content-Type": "application/json",
    },
)

with urllib.request.urlopen(req) as resp:
    data = json.loads(resp.read().decode("utf-8"))["data"]["user"]

repos = data["repositories"]["totalCount"]
calendar = data["contributionsCollection"]["contributionCalendar"]
contributions = calendar["totalContributions"]

week_totals = [
    sum(day["contributionCount"] for day in week["contributionDays"])
    for week in calendar["weeks"]
]

# Αν η τρέχουσα εβδομάδα έχει 0 commits ακόμα, ελέγχουμε από την προηγούμενη
if week_totals and week_totals[-1] == 0:
    week_totals.pop()

streak = 0
for total in reversed(week_totals):
    if total >= 1:
        streak += 1
    else:
        break

week_word = "week" if streak == 1 else "weeks"
new_meta = f"{contributions} contributions  ·  {repos} repositories  ·  {streak} {week_word} streak"

with open("about-card.svg", "r", encoding="utf-8") as f:
    svg = f.read()

updated_svg = re.sub(
    r'(<text[^>]*class="meta"[^>]*>).*?(</text>)',
    rf"\g<1>{new_meta}\g<2>",
    svg,
)

with open("about-card.svg", "w", encoding="utf-8") as f:
    f.write(updated_svg)
