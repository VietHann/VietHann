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
from math import pi
colors = ["#8bbcff", "#73d8ce", "#b8a4f5", "#e4b78b", "#7e96b8", "#53657d"]
parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="800" height="470" viewBox="0 0 800 470" role="img" aria-label="Viet Le engineering portfolio">',
'<defs><linearGradient id="bg" x2="1" y2="1"><stop stop-color="#182b45"/><stop offset="1" stop-color="#0b1220"/></linearGradient><pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0V24" fill="none" stroke="#94b8e9" stroke-opacity=".10"/></pattern><clipPath id="hero"><rect x="1" y="1" width="798" height="136" rx="16"/></clipPath></defs>',
'<style>text{font-family:system-ui,-apple-system,sans-serif;fill:#eef4ff}.muted{fill:#9cacc3}.eyebrow{font-size:10px;letter-spacing:2px;font-weight:600;fill:#9ebde4}.panel{fill:#101b2b;stroke:#293950}.metric{font-size:39px;font-weight:600} .signal{animation:signal 5.5s linear infinite}.node{animation:node 3.6s ease-in-out infinite}@keyframes signal{from{stroke-dashoffset:100;opacity:.15}25%{opacity:1}75%{opacity:.85}to{stroke-dashoffset:0;opacity:.15}}@keyframes node{0%,100%{opacity:.25}50%{opacity:1}} .orbit{transform-origin:670px 69px;animation:orbit 24s linear infinite}.core{animation:pulse 3s ease-in-out infinite;transform-origin:670px 69px}.segment{animation:reveal 1.4s cubic-bezier(.16,1,.3,1) both}.metric{animation:rise .9s ease-out both}@keyframes orbit{to{transform:rotate(360deg)}}@keyframes pulse{50%{opacity:.45;transform:scale(1.7)}}@keyframes reveal{from{opacity:0;stroke-dasharray:0 484}to{opacity:1}}@keyframes rise{from{opacity:0;transform:translateY(7px)}to{opacity:1;transform:translateY(0)}}@media(prefers-reduced-motion:reduce){*{animation:none!important}}</style>',
'<rect x="1" y="1" width="798" height="136" rx="16" fill="url(#bg)" stroke="#354b68"/><g clip-path="url(#hero)"><rect x="480" width="320" height="137" fill="url(#grid)"/><g>']
# Layered signal field: phase-shifted waves and travelling highlights.
from math import sin, cos
for i in range(17):
    coords = []
    for j in range(81):
        x = 475+j*4.2
        y = 69 + (i-8)*4 + 19*sin(j*.075+i*.18) + 8*cos(j*.12-i*.24)
        coords.append(f"{x:.1f},{y:.1f}")
    d = "M" + " L".join(coords)
    parts.append(f'<path d="{d}" fill="none" stroke="#779bce" stroke-width=".65" opacity="{.16+.018*i}"/>')
    if i%3==0:
        parts.append(f'<path class="signal" style="animation-delay:{-i*.65}s" d="{d}" pathLength="100" fill="none" stroke="#b9e4ff" stroke-width="1.8" stroke-linecap="round" stroke-dasharray="9 91"/>')
for i in range(12):
    x=490+i*26
    y=69+19*sin(i*.48)
    parts.append(f'<circle class="node" style="animation-delay:{-i*.37}s" cx="{x}" cy="{y:.1f}" r="2" fill="#b9e4ff"/>')
parts.extend(['</g>','</g><text x="28" y="31" class="eyebrow">RESEARCH ENGINEERING / GITHUB</text><text x="28" y="78" font-size="39" font-weight="600">Engineering footprint</text><text x="30" y="108" class="muted" font-size="13">Public code, experimentation and collaboration</text>',
'<rect class="panel" x="1" y="149" width="254" height="320" rx="15"/><rect class="panel" x="267" y="149" width="532" height="320" rx="15"/>',
'<text x="25" y="180" class="eyebrow">01 / ACTIVITY</text>'])
for i,(value,label) in enumerate([(len(repos),"Owned repositories"),(commits,"Indexed commits"),(prs,"Pull requests")]):
    y = 229+i*88
    parts.append(f'<text x="25" y="{y}" class="metric" style="animation-delay:{i*.16}s">{value:,}</text><text x="27" y="{y+21}" class="muted" font-size="12">{label}</text>')
    if i<2:
        parts.append(f'<path d="M25 {y+35}H230" stroke="#293950"/>')
parts.extend(['<text x="291" y="180" class="eyebrow">02 / LANGUAGE COMPOSITION</text>','<circle cx="393" cy="306" r="77" fill="none" stroke="#26364b" stroke-width="18"/>'])
circ = 2*pi*77
offset = 0
for i,(name,count) in enumerate(items):
    length = circ*count/total
    parts.append(f'<circle class="segment" style="animation-delay:{i*.12}s" cx="393" cy="306" r="77" fill="none" stroke="{colors[i]}" stroke-width="18" stroke-dasharray="{max(0,length-2):.3f} {circ-max(0,length-2):.3f}" stroke-dashoffset="{-offset:.3f}" transform="rotate(-90 393 306)"/>')
    offset += length
    y = 222+i*34
    parts.append(f'<rect x="500" y="{y-9}" width="9" height="9" rx="2" fill="{colors[i]}"/><text x="519" y="{y}" font-size="12">{escape(name)}</text><text x="775" y="{y}" text-anchor="end" font-size="13" font-weight="600">{100*count/total:.1f}%</text>')
parts.append(f'<text x="393" y="304" text-anchor="middle" font-size="32" font-weight="600">{len(languages)}</text><text x="393" y="325" text-anchor="middle" class="muted" font-size="11">languages</text>')
parts.append('<path d="M291 431H775" stroke="#293950"/><text x="291" y="451" class="muted" font-size="10">Source bytes · public non-fork repositories · indexed activity</text></svg>')
Path("assets").mkdir(exist_ok=True)
Path("assets/analytics.svg").write_text("\n".join(parts), encoding="utf-8")
