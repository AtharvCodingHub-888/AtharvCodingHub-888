import base64
import io
import sys
from PIL import Image
from rembg import remove, new_session


def make_photo_card(input_path):
    print("Removing background (using u2net portrait model)...")
    session = new_session("u2net")
    with open(input_path, "rb") as f:
        no_bg = remove(f.read(), session=session)
    img = Image.open(io.BytesIO(no_bg)).convert("RGBA")

    # Tight-crop transparent edges around person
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

    inner_x = 10
    inner_y = pad_top - 4
    inner_w = card_w - 20
    inner_h = card_h - pad_top - 4

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{card_w}" height="{card_h}" viewBox="0 0 {card_w} {card_h}">
    <style>
        @keyframes glowPulse {{
            0%, 100% {{ stroke-opacity: 0.72; }}
            50% {{ stroke-opacity: 1; }}
        }}
        @keyframes photoReveal {{
            0% {{ opacity: 0; transform: translateY(8px); }}
            100% {{ opacity: 1; transform: translateY(0); }}
        }}
        @keyframes holoSweep {{
            0% {{ transform: translateY(-48px); opacity: 0; }}
            15% {{ opacity: 0.9; }}
            85% {{ opacity: 0.9; }}
            100% {{ transform: translateY({inner_h + 12}px); opacity: 0; }}
        }}
        .neon-border {{
            animation: glowPulse 3.2s ease-in-out infinite;
        }}
        .win-title {{
            font-family: 'Brush Script MT', 'Lucida Handwriting', cursive;
            font-size: 16px;
            fill: #ff4d6d;
            letter-spacing: 0.5px;
        }}
        .photo-layer {{
            animation: photoReveal 1.2s ease-out forwards;
        }}
        .holo-scan {{
            animation: holoSweep 4.2s ease-in-out infinite;
        }}
    </style>
    <defs>
        <radialGradient id="bgGlow" cx="50%" cy="55%" r="60%">
            <stop offset="0%" stop-color="#2b0912" />
            <stop offset="100%" stop-color="#0b090d" />
        </radialGradient>
        <filter id="photo-red-neon" x="-20%" y="-20%" width="140%" height="140%">
            <feGaussianBlur stdDeviation="3.5" result="blur1" />
            <feGaussianBlur stdDeviation="7" result="blur2" />
            <feMerge>
                <feMergeNode in="blur2" />
                <feMergeNode in="blur1" />
                <feMergeNode in="SourceGraphic" />
            </feMerge>
        </filter>
        <linearGradient id="scanGrad" x1="0%" y1="0%" x2="0%" y2="100%">
            <stop offset="0%" stop-color="#ff1e42" stop-opacity="0" />
            <stop offset="50%" stop-color="#ff4d6d" stop-opacity="0.45" />
            <stop offset="100%" stop-color="#ff1e42" stop-opacity="0" />
        </linearGradient>
        <clipPath id="portrait-clip">
            <rect x="{inner_x}" y="{inner_y}" width="{inner_w}" height="{inner_h}" rx="8" />
        </clipPath>
    </defs>
    <rect x="1.5" y="1.5" width="{card_w - 3}" height="{card_h - 3}" rx="10" fill="url(#bgGlow)" />
    <rect x="1.5" y="1.5" width="{card_w - 3}" height="{card_h - 3}" rx="10" fill="none" stroke="#ff1e42" stroke-width="2" filter="url(#photo-red-neon)" class="neon-border" />
    <circle cx="20" cy="20" r="5.5" fill="#ff1e42" filter="url(#photo-red-neon)" />
    <circle cx="38" cy="20" r="5.5" fill="#ffbd2e" opacity="0.85" />
    <circle cx="56" cy="20" r="5.5" fill="#27c93f" opacity="0.85" />
    <text x="76" y="25" class="win-title" filter="url(#photo-red-neon)">atharva.png</text>
    <rect x="{inner_x}" y="{inner_y}" width="{inner_w}" height="{inner_h}" rx="8" fill="none" stroke="#ff1e42" stroke-width="1" stroke-opacity="0.45" filter="url(#photo-red-neon)" />
    <g clip-path="url(#portrait-clip)">
        <image href="data:image/png;base64,{b64}" x="{x_pos}" y="{y_pos}" width="{img_w}" height="{img_h}" class="photo-layer" />
        <rect x="{inner_x}" y="{inner_y}" width="{inner_w}" height="40" fill="url(#scanGrad)" class="holo-scan" />
    </g>
</svg>'''

    with open("ascii-portrait.svg", "w", encoding="utf-8") as f:
        f.write(svg)
    print("Generated animated real-photo card: ascii-portrait.svg")
