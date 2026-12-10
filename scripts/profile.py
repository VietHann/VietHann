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
palette = {"Python":"#557fae","TypeScript":"#4f9a99","Jupyter Notebook":"#d69a63","HTML":"#b97778","C#":"#8e85b6","Other":"#9ca3af"}
fallback = ["#557fae","#4f9a99","#d69a63","#b97778","#8e85b6","#9ca3af"]
height = 290
parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="760" height="290" viewBox="0 0 760 290" role="img" aria-label="Repository analytics">',
'<style>text{font-family:system-ui,-apple-system,sans-serif;fill:#182b40}.muted{fill:#65758a}.panel{fill:#f8fafc;stroke:#dce3eb}.rule{stroke:#dce3eb}@media(prefers-color-scheme:dark){text{fill:#e5edf6}.muted{fill:#9baec3}.panel{fill:#111c2b;stroke:#29394d}.rule{stroke:#29394d}}</style>',
'<rect class="panel" x="1" y="1" width="758" height="288" rx="12"/>',
'<text x="28" y="31" class="muted" font-size="10" font-weight="600" letter-spacing="2">ENGINEERING / PUBLIC ACTIVITY</text>']
for x, value, label in [(28,len(repos),"Repositories"),(280,commits,"Indexed commits"),(532,prs,"Pull requests")]:
    parts.append(f'<text x="{x}" y="82" font-size="36" font-weight="600">{value:,}</text><text class="muted" x="{x}" y="104" font-size="12">{label}</text>')
parts.extend(['<path class="rule" d="M28 126H732"/>','<text x="28" y="153" font-size="14" font-weight="600">Language distribution</text>','<text x="732" y="153" class="muted" font-size="11" text-anchor="end">By source bytes</text>','<defs><clipPath id="bar"><rect x="28" y="168" width="704" height="12" rx="6"/></clipPath></defs><g clip-path="url(#bar)">'])
x = 28
for i,(name,count) in enumerate(items):
    w = 704 * count / total
    color = palette.get(name,fallback[i % len(fallback)])
    parts.append(f'<rect x="{x:.3f}" y="168" width="{w:.3f}" height="12" fill="{color}"/>')
    x += w
parts.append('</g>')
for i,(name,count) in enumerate(items):
    x = 28 + (i % 3)*252
    y = 207 + (i // 3)*27
    color = palette.get(name,fallback[i % len(fallback)])
    parts.append(f'<circle cx="{x+4}" cy="{y-4}" r="4" fill="{color}"/><text x="{x+16}" y="{y}" font-size="12">{escape(name)}</text><text x="{x+196}" y="{y}" class="muted" text-anchor="end" font-size="12">{100*count/total:.1f}%</text>')
parts.append('<text class="muted" x="28" y="269" font-size="10">Owned public repositories, excluding forks · GitHub search-indexed activity</text></svg>')
Path("assets").mkdir(exist_ok=True)
Path("assets/analytics.svg").write_text("\n".join(parts), encoding="utf-8")
