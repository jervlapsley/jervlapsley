import json
import os
import re
import urllib.request

CREDLY_USER = os.environ.get("CREDLY_USER", "jervlapsley").strip()
BADGE_SIZE = os.environ.get("BADGE_SIZE", "80").strip()
README_PATH = "README.md"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept": "application/json, text/html",
}

# 1. Resolve Credly's redirect to find your canonical profile URL
profile_req = urllib.request.Request(
    f"https://www.credly.com/users/{CREDLY_USER}", headers=HEADERS
)
with urllib.request.urlopen(profile_req, timeout=15) as resp:
    final_url = resp.geturl().rstrip("/")

# Strip trailing '/badges' or '/badges/credly' if present, then append '/badges.json'
base_profile_url = re.sub(r"/badges(?:/credly)?$", "", final_url)
json_url = f"{base_profile_url}/badges.json"
print(f"Fetching JSON from: {json_url}")

# 2. Fetch the JSON badge data
json_req = urllib.request.Request(json_url, headers=HEADERS)
with urllib.request.urlopen(json_req, timeout=15) as resp:
    badges = json.loads(resp.read().decode("utf-8")).get("data", [])

# 3. Build uniform HTML <img> tags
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

# 4. Update README.md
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

print(f"Successfully updated README with {len(html_lines) - 2} badges.")
