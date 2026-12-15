import json
from datetime import datetime

PALETTE = ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"]

with open("data/contributions.json", "r", encoding="utf-8") as f:
    data = json.load(f)

days = data["days"]
rects = []
for idx, day in enumerate(days):
    dt = datetime.strptime(day["date"], "%Y-%m-%d")
    row = (dt.weekday() + 1) % 7
    col = idx // 7
    x = 24 + col * 15.2
    y = 32 + row * 15.2
    color = PALETTE[min(day["level"], 4)]
    delay = round((col + row) * 0.015, 3)

    rects.append(
        f'<rect class="cell" x="{x:.1f}" y="{y:.1f}" width="11.5" height="11.5" '
        f'rx="2.5" fill="{color}" style="animation-delay:{delay}s" />'
    )

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="860" height="175" viewBox="0 0 860 175">
  <style>
    .cell {{ opacity: 0; animation: dropIn 0.35s ease-out forwards; }}
    @keyframes dropIn {{
      from {{ opacity: 0; transform: translateY(-6px); }}
      to {{ opacity: 1; transform: translateY(0); }}
    }}
  </style>
  <rect width="100%" height="100%" rx="8" fill="#0d1117" stroke="#30363d" />
  {"".join(rects)}
  <text x="24" y="158" font-family="monospace" font-size="12" fill="#8b949e">
    {data["total"]} contributions in the last year
  </text>
  <text x="695" y="158" font-family="monospace" font-size="11" fill="#8b949e">Less</text>
  {"".join(f'<rect x="{730 + i*15}" y="148" width="11" height="11" rx="2" fill="{c}"/>' for i, c in enumerate(PALETTE))}
  <text x="810" y="158" font-family="monospace" font-size="11" fill="#8b949e">More</text>
</svg>'''

with open("contrib-heatmap.svg", "w", encoding="utf-8") as f:
    f.write(svg)
print("Generated contrib-heatmap.svg")
