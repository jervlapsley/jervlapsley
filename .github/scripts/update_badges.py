import json
import os
import re
import urllib.request

CREDLY_USER = os.environ.get("CREDLY_USER", "jervlapsley")
BADGE_SIZE = os.environ.get("BADGE_SIZE", "80")
README_PATH = "README.md"

url = f"https://credly.com/{CREDLY_USER}/badges.json"
req = urllib.request.Request(
    url,
    headers={"Accept": "application/json", "User-Agent": "Mozilla/5.0"},
)

with urllib.request.urlopen(req) as resp:
    badges = json.loads(resp.read().decode("utf-8")).get("data", [])

html_lines = ['<p align="left">']
for badge in badges:
    if badge.get("state") != "accepted" or badge.get("public") is False:
        continue

    template = badge.get("badge_template", {})
    name = template.get("name", "Credly Badge")
    badge_url = f"https://credly.com{badge['id']}"
    img_url = badge.get("image_url") or template.get("image_url", "")

    html_lines.append(
        f'  <a href="{badge_url}" target="_blank">'
        f'<img src="{img_url}" alt="{name}" width="{BADGE_SIZE}" height="{BADGE_SIZE}" />'
        f"</a>"
    )
html_lines.append("</p>")

new_section = (
    "<!--START_SECTION:badges-->\n"
    + "\n".join(html_lines)
    + "\n<!--END_SECTION:badges-->"
)

with open(README_PATH, "r", encoding="utf-8") as f:
    readme = f.read()

updated_readme = re.sub(
    r"<!--START_SECTION:badges-->.*?<!--END_SECTION:badges-->",
    new_section,
    readme,
    flags=re.DOTALL,
)

with open(README_PATH, "w", encoding="utf-8") as f:
    f.write(updated_readme)
