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
from math import pi, sin, cos
colors = ["#e5e7eb","#a6b9cf","#7c95b2","#b9a995","#69798c","#465363"]
parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="800" height="414" viewBox="0 0 800 414" role="img" aria-label="Engineering activity and language composition">',
'<style>text{font-family:system-ui,-apple-system,sans-serif;fill:#e8e9e7}.muted{fill:#a0a6ad}.small{font-size:10px;letter-spacing:1.7px}.trace{animation:travel 9s linear infinite}.contour{animation:breathe 8s ease-in-out infinite}.arc{animation:appear 1.5s ease-out both}@keyframes travel{to{stroke-dashoffset:-100}}@keyframes breathe{50%{opacity:.35}}@keyframes appear{from{opacity:0}to{opacity:1}}@media(prefers-reduced-motion:reduce){*{animation:none!important}}</style>',
'<defs><clipPath id="field"><rect x="490" y="0" width="310" height="148"/></clipPath></defs>',
'<rect x=".5" y=".5" width="799" height="413" rx="5" fill="#14171b" stroke="#343940"/>',
'<g clip-path="url(#field)">']
# Fine monochrome contour engraving, with restrained moving traces.
for i in range(23):
    pts=[]
    for j in range(121):
        x=480+j*2.8
        y=73+(i-11)*5.4+24*sin(j*.035+i*.10)+12*cos(j*.072-i*.16)
        pts.append(f"{x:.2f},{y:.2f}")
    d="M"+" L".join(pts)
    parts.append(f'<path class="contour" style="animation-delay:{-i*.31}s" d="{d}" fill="none" stroke="#9baec4" stroke-width=".65" opacity=".48"/>')
    if i in (5,11,17):
        parts.append(f'<path class="trace" style="animation-delay:{-i*.47}s" d="{d}" pathLength="100" fill="none" stroke="#e2e9ef" stroke-width="1.1" stroke-dasharray="12 88"/>')
parts.extend(['</g>','<text x="30" y="34" class="small muted">VIET LE / RESEARCH ENGINEERING</text>','<text x="28" y="87" font-size="38" font-weight="500" letter-spacing="-1.5">Engineering footprint</text>','<text x="30" y="113" font-size="12" class="muted">Open-source activity and code composition</text>','<path d="M30 148H770 M30 244H770" stroke="#343940"/>'])
for i,(value,label) in enumerate([(len(repos),"Repositories"),(commits,"Indexed commits"),(prs,"Pull requests")]):
    x=30+i*252
    parts.append(f'<text x="{x}" y="200" font-size="36" font-weight="500" letter-spacing="-1">{value:,}</text><text x="{x+1}" y="222" font-size="12" class="muted">{label}</text>')
    if i<2: parts.append(f'<path d="M{x+225} 166V226" stroke="#343940"/>')
parts.append('<text x="30" y="274" class="small muted">LANGUAGE COMPOSITION</text><text x="770" y="274" text-anchor="end" font-size="11" class="muted">Source bytes</text>')
x=30
for i,(name,count) in enumerate(items):
    w=740*count/total
    parts.append(f'<rect class="arc" style="animation-delay:{i*.12}s" x="{x:.2f}" y="291" width="{max(0,w-2):.2f}" height="15" fill="{colors[i]}"/>')
    x+=w
    lx=30+(i%3)*252
    ly=333+(i//3)*25
    parts.append(f'<rect x="{lx}" y="{ly-8}" width="8" height="8" fill="{colors[i]}"/><text x="{lx+16}" y="{ly}" font-size="12">{escape(name)}</text><text x="{lx+220}" y="{ly}" font-size="12" text-anchor="end" class="muted">{100*count/total:.1f}%</text>')
parts.append('<path d="M30 378H770" stroke="#343940"/><text x="30" y="397" font-size="10" class="muted">Public non-fork repositories / GitHub search-indexed activity</text></svg>')
Path("assets").mkdir(exist_ok=True)
Path("assets/analytics.svg").write_text("\n".join(parts), encoding="utf-8")
