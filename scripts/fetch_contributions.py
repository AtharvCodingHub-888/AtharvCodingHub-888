import json
import re
import requests
from bs4 import BeautifulSoup

USERNAME = "AtharvCodingHub-888"
URL = f"https://github.com/users/{USERNAME}/contributions"

resp = requests.get(URL, headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
resp.raise_for_status()
soup = BeautifulSoup(resp.text, "html.parser")

h2 = soup.find("h2")
total_match = re.search(r"([\d,]+)\s+contributions", h2.get_text() if h2 else "")
total_str = total_match.group(1) if total_match else "0"

days = []
for td in soup.find_all("td", attrs={"data-date": True}):
    days.append({
        "date": td["data-date"],
        "level": int(td.get("data-level", 0))
    })

days.sort(key=lambda d: d["date"])

with open("data/contributions.json", "w", encoding="utf-8") as f:
    json.dump({"total": total_str, "days": days}, f, indent=2)
print(f"Fetched {len(days)} days ({total_str} total contributions)")
