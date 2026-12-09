import json
import os
import urllib.request
from collections import Counter
from pathlib import Path
from html import escape

USER = "VietHann"
def api(path):
    req = urllib.request.Request("https://api.github.com" + path, headers={
        "Authorization": "Bearer " + os.environ["GH_TOKEN"],
        "Accept": "application/vnd.github+json",
        "User-Agent": "profile-analytics"})
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.load(response)

repos = []
page = 1
while True:
    batch = api(f"/users/{USER}/repos?type=owner&per_page=100&page={page}")
    repos.extend(r for r in batch if not r["fork"] and r["name"].lower() != USER.lower())
    if len(batch) < 100:
        break
    page += 1
languages = Counter()
for repo in repos:
    languages.update(api(f"/repos/{USER}/{repo['name']}/languages"))
total = sum(languages.values())
items = languages.most_common(5)
if len(languages) > 5:
    items.append(("Other", total - sum(v for _, v in items)))
commits = api(f"/search/commits?q=author:{USER}+is:public&per_page=1")["total_count"]
prs = api(f"/search/issues?q=author:{USER}+type:pr+is:public&per_page=1")["total_count"]
height = 120 + 28 * len(items)
parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="680" height="{height}" viewBox="0 0 680 {height}" role="img" aria-label="Public GitHub activity and language distribution">',
'<style>text{font-family:system-ui,sans-serif;fill:#24292f;font-size:13px}.muted{fill:#57606a}.bar{fill:#64748b}.track{fill:#e5e7eb}@media(prefers-color-scheme:dark){text{fill:#e6edf3}.muted{fill:#8b949e}.track{fill:#30363d}.bar{fill:#94a3b8}}</style>',
f'<text x="0" y="20" font-weight="600">{len(repos)} repositories · {commits} indexed commits · {prs} pull requests</text>',
'<text x="0" y="55" font-weight="600">Languages by source bytes</text>']
for i, (name, count) in enumerate(items):
    y = 82 + i * 28
    pct = 100 * count / total
    parts.append(f'<text x="0" y="{y}">{escape(name)}</text><rect class="track" x="180" y="{y-10}" width="400" height="7" rx="3"/><rect class="bar" x="180" y="{y-10}" width="{4*pct:.2f}" height="7" rx="3"/><text class="muted" x="670" y="{y}" text-anchor="end">{pct:.1f}%</text>')
parts.append(f'<text class="muted" x="0" y="{height-8}">Public data · owned non-fork repositories · indexed public activity</text></svg>')
Path("assets").mkdir(exist_ok=True)
Path("assets/analytics.svg").write_text("\n".join(parts), encoding="utf-8")
