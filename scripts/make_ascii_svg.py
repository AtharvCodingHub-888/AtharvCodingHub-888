from PIL import Image
import html

RAMP = " .`:-=+*cs#%@"
COLS, ROWS = 95, 52
CHAR_W, CHAR_H = 6.2, 11.5

img = Image.open("source-prepped.png").resize((COLS, ROWS))
pixels = img.load()

width = int(COLS * CHAR_W) + 20
height = int(ROWS * CHAR_H) + 20

defs = []
lines = []

for r in range(ROWS):
    row_chars = []
    for c in range(COLS):
        brightness = pixels[c, r]
        idx = int((255 - brightness) / 256 * len(RAMP))
        row_chars.append(RAMP[min(idx, len(RAMP) - 1)])
    
    text_str = html.escape("".join(row_chars))
    y_pos = 18 + r * CHAR_H
    delay = round(r * 0.045, 3)

    defs.append(f'''
    <clipPath id="clip-{r}">
      <rect x="10" y="{y_pos - 10}" width="0" height="{CHAR_H + 2}">
        <animate attributeName="width" from="0" to="{width}" dur="0.35s" begin="{delay}s" fill="freeze" />
      </rect>
    </clipPath>''')

    lines.append(f'<text x="10" y="{y_pos}" clip-path="url(#clip-{r})">{text_str}</text>')

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
  <rect width="100%" height="100%" rx="8" fill="#0d1117" stroke="#30363d" />
  <defs>{"".join(defs)}</defs>
  <g font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="10" fill="#c9d1d9" xml:space="preserve">
    {"".join(lines)}
  </g>
</svg>'''

with open("ascii-portrait.svg", "w", encoding="utf-8") as f:
    f.write(svg)
print("Generated ascii-portrait.svg")
