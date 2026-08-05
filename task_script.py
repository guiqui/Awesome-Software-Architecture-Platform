import os
import re
import urllib.request
import json
import subprocess

REPO_DIR = r"C:\Users\ishan\Documents\Projects\Awesome-Software-Architecture-Platform"
os.chdir(REPO_DIR)

def run_git(commit_msg, push=True):
    subprocess.run(["git", "add", "."], check=True)
    subprocess.run(["git", "commit", "-m", commit_msg], check=False)
    if push:
        subprocess.run(["git", "push"], check=False)

def read_readme():
    with open("README.md", "r", encoding="utf-8") as f:
        return f.read()

def write_readme(content):
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(content)

# 1. SaaS products company size
content = read_readme()

table_match = re.search(r'(\| Platform .*?\n)(\| --- .*?\n)((?:\| .*?\n)+)', content)
if table_match:
    header = table_match.group(1).strip() + " | Company Size (Est.) |\n"
    divider = table_match.group(2).strip() + " --- |\n"
    rows_str = table_match.group(3).strip().split('\n')
    
    rows = []
    sizes = {
        "LeanIX (SAP)": ("$1B+", 1000000000),
        "Software AG Alfabet": ("$1B+", 1000000000),
        "Ardoq": ("$100M+", 100000000),
        "Orbus Infinity": ("$100M+", 100000000),
        "Bizzdesign": ("$50M+", 50000000),
        "MEGA HOPEX": ("$50M+", 50000000),
        "Sparx Systems": ("$20M+", 20000000),
        "ValueBlue": ("$10M+", 10000000),
        "IcePanel": ("<$5M", 1000000),
        "Structurizr": ("<$1M", 500000),
    }
    
    for row in rows_str:
        if not row.strip(): continue
        val = 0
        size_str = "Unknown"
        for k, (s, v) in sizes.items():
            if k in row:
                val = v
                size_str = s
                break
        rows.append((val, row.strip() + f" | {size_str} |"))
    
    rows.sort(key=lambda x: x[0], reverse=True)
    new_table = header + divider + "\n".join([r[1] for r in rows]) + "\n"
    content = content[:table_match.start()] + new_table + content[table_match.end():]
    write_readme(content)
    run_git("Added company size and sorted the SaaS based on that")

# 2. Open-Source Stars
content = read_readme()

os_start = content.find("## Open-Source GitHub Projects")
os_end = content.find("### Additional Strong Open-Source Options")
os_section = content[os_start:os_end]

items = re.findall(r'- \*\*\[(.*?)\]\((.*?)\)\*\*(.*?)\n(.*?(?:\n|$))', os_section)

parsed_items = []
for name, link, extra, desc in items:
    stars = 0
    if "github.com" in link:
        parts = link.rstrip('/').split('/')
        if len(parts) >= 2:
            owner, repo = parts[-2], parts[-1]
            try:
                req = urllib.request.Request(f"https://api.github.com/repos/{owner}/{repo}")
                req.add_header('User-Agent', 'Mozilla/5.0')
                with urllib.request.urlopen(req) as response:
                    data = json.loads(response.read().decode())
                    stars = data.get('stargazers_count', 0)
            except Exception as e:
                pass
            badge = f' [![GitHub stars](https://img.shields.io/github/stars/{owner}/{repo}?style=social&color=white)](https://github.com/{owner}/{repo}/stargazers)'
        else:
            badge = ""
    else:
        badge = ""
    parsed_items.append((stars, name, link, badge, extra, desc))

parsed_items.sort(key=lambda x: x[0], reverse=True)

new_os_section = "## Open-Source GitHub Projects\n\n"
for stars, name, link, badge, extra, desc in parsed_items:
    new_os_section += f"- **[{name}]({link})**{badge}{extra}\n{desc}\n"

content = content[:os_start] + new_os_section + content[os_end:]
write_readme(content)
run_git("Added github stars and sorted the opensource based on that")

# 3. Add more open source options
content = read_readme()
more_projects = [
    ("Backstage", "https://github.com/backstage/backstage", "  ", "  An open platform for building developer portals.\n"),
    ("C4-Builder", "https://github.com/adrianvlupu/C4-Builder", "  ", "  A tool to compile and export C4-based diagrams.\n"),
    ("System Design Primer", "https://github.com/donnemartin/system-design-primer", "  ", "  Learn how to design large-scale systems.\n")
]

for name, link, extra, desc in more_projects:
    stars = 0
    parts = link.rstrip('/').split('/')
    owner, repo = parts[-2], parts[-1]
    try:
        req = urllib.request.Request(f"https://api.github.com/repos/{owner}/{repo}")
        req.add_header('User-Agent', 'Mozilla/5.0')
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode())
            stars = data.get('stargazers_count', 0)
    except:
        pass
    badge = f' [![GitHub stars](https://img.shields.io/github/stars/{owner}/{repo}?style=social&color=white)](https://github.com/{owner}/{repo}/stargazers)'
    parsed_items.append((stars, name, link, badge, extra, desc))

parsed_items.sort(key=lambda x: x[0], reverse=True)

new_os_section = "## Open-Source GitHub Projects\n\n"
for stars, name, link, badge, extra, desc in parsed_items:
    new_os_section += f"- **[{name}]({link})**{badge}{extra}\n{desc}\n"

os_start = content.find("## Open-Source GitHub Projects")
os_end = content.find("### Additional Strong Open-Source Options")
content = content[:os_start] + new_os_section + content[os_end:]
write_readme(content)
run_git("added more opensource options")


# 4. Generate SVG banner and add it
os.makedirs("assets", exist_ok=True)
svg_content = '''<svg width="800" height="200" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="grad1" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:rgb(2,0,36);stop-opacity:1" />
      <stop offset="50%" style="stop-color:rgb(9,9,121);stop-opacity:1" />
      <stop offset="100%" style="stop-color:rgb(0,212,255);stop-opacity:1" />
    </linearGradient>
  </defs>
  <rect width="800" height="200" fill="url(#grad1)" />
  <text x="50%" y="50%" dominant-baseline="middle" text-anchor="middle" fill="white" font-size="40" font-family="Arial, sans-serif" font-weight="bold">
    Awesome Software Architecture
  </text>
  <circle cx="50" cy="50" r="10" fill="white">
    <animate attributeName="cy" values="50;150;50" dur="2s" repeatCount="indefinite" />
  </circle>
  <circle cx="750" cy="150" r="10" fill="white">
    <animate attributeName="cy" values="150;50;150" dur="2s" repeatCount="indefinite" />
  </circle>
</svg>'''
with open("assets/banner.svg", "w", encoding="utf-8") as f:
    f.write(svg_content)

content = read_readme()
content = f"![Banner](assets/banner.svg)\n\n" + content
write_readme(content)
run_git("added banner")


# 5. Decorate with Emojis
content = read_readme()
content = content.replace("## Top Software Architecture", "## 🏆 Top Software Architecture")
content = content.replace("## Table of Contents", "## 📚 Table of Contents")
content = content.replace("## SaaS/Hosted Platforms", "## ☁️ SaaS/Hosted Platforms")
content = content.replace("## Open-Source GitHub Projects", "## 💻 Open-Source GitHub Projects")
content = content.replace("## How to Contribute", "## 🤝 How to Contribute")
content = content.replace("## Disclaimer", "## ⚠️ Disclaimer")
write_readme(content)
run_git("added emojis")


# 6. SEO friendly
content = read_readme()
content = content.replace(
    "This repository tracks notable **SaaS platforms**",
    "This curated awesome list repository tracks the best notable **SaaS platforms**, enterprise architecture tools, C4 modeling software,"
)
write_readme(content)
run_git("seo optimised")


# 7. Badges left and right
content = read_readme()
left_badges = '<a href="https://github.com/ishandutta2007/Awesome-Awesome-Awesome"><img src="https://img.shields.io/badge/Awesome-%E2%9C%94-blueviolet?style=flat-square&logo=github" alt="Awesome"/></a><a href="https://discord.gg/jc4xtF58Ve"><img src="https://img.shields.io/badge/Discord-5865F2?style=for-the-badge&logo=discord&logoColor=white" alt="Discord" /></a>'
right_badge = '<a href="https://github.com/ishandutta2007"><img alt="GitHub followers" src="https://img.shields.io/github/followers/ishandutta2007?label=Follow" /></a>'

title_idx = content.find("# Awesome-Software-Architecture-Platform")
if title_idx != -1:
    end_of_line = content.find("\\n", title_idx)
    content = content[:end_of_line+1] + f"\\n{left_badges}\\n" + content[end_of_line+1:]
write_readme(content)
run_git("badges to left added")

content = read_readme()
left_badges_idx = content.find(left_badges)
if left_badges_idx != -1:
    content = content.replace(left_badges, left_badges + " " + right_badge)
write_readme(content)
run_git("badges to right added")


# 8. Star history
content = read_readme()
star_history = """
## 📈 Star History
<div align="center">
<a href="https://www.star-history.com/?repos=ishandutta2007/Awesome-Software-Architecture-Platform&type=date&legend=bottom-right">
<picture>
<source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/chart?repos=ishandutta2007/Awesome-Software-Architecture-Platform&type=date&theme=dark&legend=bottom-right" />
<source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/chart?repos=ishandutta2007/Awesome-Software-Architecture-Platform&type=date&legend=bottom-right" />
<img alt="Star History Chart" src="https://api.star-history.com/chart?repos=ishandutta2007/Awesome-Software-Architecture-Platform&type=date&legend=bottom-right" />
</picture>
</a>
</div>
"""
content = content + star_history
write_readme(content)
run_git("star history added")


# 9. Replace chartrepos
content = read_readme()
content = content.replace("chartrepos", "chart?repos")
write_readme(content)
run_git("fixed star plot")


# 10. Replace awesome link
content = read_readme()
content = content.replace("https://github.com/sindresorhus/awesome", "https://github.com/ishandutta2007/Awesome-Awesome-Awesome")
write_readme(content)
run_git("invalid awesome link fixed")
