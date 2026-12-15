from PIL import Image
import html

# Smoother 16-level shading ramp for photo-realistic ASCII
RAMP = "  .`',:-~=+*oahkbdpqwmZO0QLCJUYXzcvunxrjft/\\|()1{}[]?-_+~<>i!lI;:,\"^`'. "
RAMP = " .'`^\",:;Il!i><~+_-?][}{1)(|/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$"

img = Image.open("source-prepped.png")
orig_w, orig_h = img.size

COLS = 115
CHAR_W, CHAR_H = 5.0, 9.2
# Preserve exact visual aspect ratio of your photo
ROWS = int(COLS * (orig_h / orig_w) * (CHAR_W / CHAR_H))

img = img.resize((COLS, ROWS), Image.Resampling.LANCZOS)
pixels = img.load()

width = int(COLS * CHAR_W) + 20
height = int(ROWS * CHAR_H) + 20

defs = []
lines = []

for r in range(ROWS):
    row_chars = []
    for c in range(COLS):
        brightness = pixels[c, r]
        # Keep near-white background completely blank
        if brightness > 242:
            row_chars.append(" ")
        else:
            idx = int((242 - brightness) / 243 * (len(RAMP) - 1))
            row_chars.append(RAMP[max(0, min(idx, len(RAMP) - 1))])
    
    text_str = html.escape("".join(row_chars))
    y_pos = 16 + r * CHAR_H
    delay = round(r * 0.035, 3)

    defs.append(f'''
    <clipPath id="clip-{r}">
      <rect x="10" y="{y_pos - 8}" width="0" height="{CHAR_H + 2}">
        <animate attributeName="width" from="0" to="{width}" dur="0.3s" begin="{delay}s" fill="freeze" />
      </rect>
    </clipPath>''')

    lines.append(f'<text x="10" y="{y_pos}" clip-path="url(#clip-{r})">{text_str}</text>')

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
  <rect width="100%" height="100%" rx="8" fill="#0d1117" stroke="#30363d" />
  <defs>{"".join(defs)}</defs>
  <g font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="8.2" fill="#e6edf3" xml:space="preserve">
    {"".join(lines)}
  </g>
</svg>'''

with open("ascii-portrait.svg", "w", encoding="utf-8") as f:
    f.write(svg)
print(f"Generated high-detail ascii-portrait.svg ({COLS}x{ROWS})")
