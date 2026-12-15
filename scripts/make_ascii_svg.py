import base64
import io
import sys
from PIL import Image
from rembg import remove, new_session

def make_photo_card(input_path):
    # Remove background cleanly using u2net
    session = new_session("u2net")
    with open(input_path, "rb") as f:
        no_bg = remove(f.read(), session=session)

    img = Image.open(io.BytesIO(no_bg)).convert("RGBA")

    # Crop tight around you so your face and shoulders fill the terminal frame
    bbox = img.getbbox()
    if bbox:
        img = img.crop(bbox)

    # Fit cleanly inside a 370x400 terminal card (matching info-card.svg height)
    card_w, card_h = 370, 400
    pad_top = 44  # space for terminal top bar
    avail_h = card_h - pad_top - 10
    avail_w = card_w - 20

    img.thumbnail((avail_w, avail_h), Image.Resampling.LANCZOS)
    img_w, img_h = img.size
    x_pos = (card_w - img_w) // 2
    y_pos = card_h - img_h - 6  # align neatly to bottom edge of card

    # Encode optimized PNG to base64 so SVG is 100% self-contained
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")

    # Create horizontal scanline reveal strips
    strips = 28
    strip_h = card_h / strips
    defs = []
    layers = []

    for i in range(strips):
        y = i * strip_h
        delay = round(i * 0.04, 3)
        defs.append(f'''
        <clipPath id="scan-{i}">
          <rect x="0" y="{y:.1f}" width="0" height="{strip_h + 1:.1f}">
            <animate attributeName="width" from="0" to="{card_w}" dur="0.35s" begin="{delay}s" fill="freeze" />
          </rect>
        </clipPath>''')
        layers.append(
            f'<image href="data:image/png;base64,{b64}" x="{x_pos}" y="{y_pos}" '
            f'width="{img_w}" height="{img_h}" clip-path="url(#scan-{i})" />'
        )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{card_w}" height="{card_h}" viewBox="0 0 {card_w} {card_h}">
  <defs>
    <radialGradient id="bgGlow" cx="50%" cy="55%" r="60%">
      <stop offset="0%" stop-color="#1c2536" />
      <stop offset="100%" stop-color="#0d1117" />
    </radialGradient>
    {"".join(defs)}
  </defs>
  <rect width="100%" height="100%" rx="8" fill="url(#bgGlow)" stroke="#30363d" />
  <circle cx="20" cy="20" r="6" fill="#ff5f56" />
  <circle cx="40" cy="20" r="6" fill="#ffbd2e" />
  <circle cx="60" cy="20" r="6" fill="#27c93f" />
  <text x="85" y="24" font-family="monospace" font-size="12" fill="#8b949e">atharva.png</text>
  <line x1="0" y1="38" x2="{card_w}" y2="38" stroke="#30363d" />
  {"".join(layers)}
</svg>'''

    with open("ascii-portrait.svg", "w", encoding="utf-8") as f:
        f.write(svg)
    print("Generated animated real-photo card: ascii-portrait.svg")

if __name__ == "__main__":
    make_photo_card(sys.argv[1])
