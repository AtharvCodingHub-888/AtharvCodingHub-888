import json
from datetime import datetime

PALETTE = ["#161b22", "#0e4429", "#008f39", "#1aff64", "#39ff14"]

with open("data/contributions.json", "r", encoding="utf-8") as f:
    data = json.load(f)

days = data["days"]
total = data["total"]
rects = []
for idx, day in enumerate(days):
    dt = datetime.strptime(day["date"], "%Y-%m-%d")
    row = (dt.weekday() + 1) % 7
    col = idx // 7
    x = 24 + col * 15.2
    y = 32 + row * 15.2
    level = min(day["level"], 4)
    color = PALETTE[level]
    delay = round((col + row) * 0.015, 3)
    wave_delay = round(delay + 0.35, 3)

    if level >= 2:
        rects.append(
            f'<rect class="cell active" x="{x:.1f}" y="{y:.1f}" width="11.5" height="11.5" '
            f'rx="2.5" fill="{color}" filter="url(#neon-green)" '
            f'style="animation-delay:{delay}s, {wave_delay}s" />'
        )
    else:
        rects.append(
            f'<rect class="cell" x="{x:.1f}" y="{y:.1f}" width="11.5" height="11.5" '
            f'rx="2.5" fill="{color}" style="animation-delay:{delay}s" />'
        )

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="860" height="175" viewBox="0 0 860 175">
    <defs>
        <filter id="neon-green" x="-40%" y="-40%" width="180%" height="180%">
            <feGaussianBlur stdDeviation="2.2" result="blur" />
            <feMerge>
                <feMergeNode in="blur" />
                <feMergeNode in="SourceGraphic" />
            </feMerge>
        </filter>
        <filter id="border-glow" x="-10%" y="-10%" width="120%" height="120%">
            <feGaussianBlur stdDeviation="2.5" result="blur" />
            <feMerge>
                <feMergeNode in="blur" />
                <feMergeNode in="SourceGraphic" />
            </feMerge>
        </filter>
    </defs>
    <style>
        .cell {{ opacity: 0; animation: dropIn 0.35s ease-out forwards; }}
        .cell.active {{ animation: dropIn 0.35s ease-out forwards, neonWave 2.8s ease-in-out infinite; }}
        @keyframes dropIn {{
            from {{ opacity: 0; transform: translateY(-6px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}
        @keyframes neonWave {{
            0%, 100% {{ opacity: 0.72; }}
            50% {{ opacity: 1; }}
        }}
    </style>
    <rect x="1" y="1" width="858" height="173" rx="8" fill="#0d1117" stroke="#39ff14" stroke-opacity="0.45" stroke-width="1.5" filter="url(#border-glow)" />
    {"".join(rects)}
    <text x="24" y="158" font-family="'Segoe UI', Ubuntu, Helvetica, Arial, sans-serif" font-size="13" font-weight="600" fill="#e6edf3">
        <tspan fill="#39ff14" filter="url(#neon-green)">{total}</tspan> contributions in the last year
    </text>
    <text x="695" y="158" font-family="monospace" font-size="11" fill="#8b949e">Less</text>
    {"".join(f'<rect x="{730 + i*15}" y="148" width="11" height="11" rx="2" fill="{c}"/>' for i, c in enumerate(PALETTE))}
    <text x="810" y="158" font-family="monospace" font-size="11" fill="#8b949e">More</text>
</svg>'''

with open("contrib-heatmap.svg", "w", encoding="utf-8") as f:
    f.write(svg)
print("Generated contrib-heatmap.svg")
