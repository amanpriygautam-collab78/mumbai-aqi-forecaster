"""Animated night background (an SVG picture we draw with code).

A simple Mumbai waterfront at night: the floodlit Gateway of India, the Taj hotel and other
buildings, the sea with shimmering light, bobbing boats, a moon, and windows that twinkle. Everything is drawn here,
so there is no photo to download. app.py calls skyline_css() and puts the result in the page style.
"""
import base64
import random

W, H = 1920, 1080
HORIZON = 600          # where the sea meets the sky


def _buildings(rng, count_range, y_base, h_range, w_range, fill, lit_prob, twinkle_prob, x0=-20, x1=W, ground=H):
    """Draw a row of tower blocks with lit windows between x0 and x1. Returns SVG text."""
    out, x = [], x0
    while x < x1:
        w = rng.randint(*w_range)
        h = rng.randint(*h_range)
        top = y_base - h
        out.append(f'<rect x="{x}" y="{top}" width="{w}" height="{ground - top}" fill="{fill}"/>')
        # windows: a grid of tiny rectangles, some lit warm, a few twinkle
        for wy in range(top + 10, ground - 8, 14):
            for wx in range(x + 6, x + w - 6, 11):
                if rng.random() < lit_prob:
                    color = rng.choice(["#FFD27A", "#FFC15E", "#FFE4A8", "#F8F1D8"])
                    cls = f' class="tw t{rng.randint(1, 4)}"' if rng.random() < twinkle_prob else ""
                    out.append(f'<rect x="{wx}" y="{wy}" width="5" height="7" fill="{color}"{cls}/>')
        x += w + rng.randint(*count_range)
    return "\n".join(out)


def _gateway(cx, ground):
    """The Gateway of India: a floodlit arch with four turrets (simple shapes)."""
    L, R = cx - 210, cx + 210
    stone, shade, dark = "url(#stone)", "#B8864A", "#2A1C12"
    parts = [
        f'<rect x="{L}" y="{ground - 210}" width="420" height="210" fill="{stone}"/>',                     # main body
        f'<rect x="{L - 6}" y="{ground - 228}" width="432" height="18" fill="{shade}"/>',                  # cornice
        f'<rect x="{cx - 95}" y="{ground - 262}" width="190" height="36" fill="{stone}"/>',                 # raised centre
        f'<rect x="{cx - 101}" y="{ground - 272}" width="202" height="10" fill="{shade}"/>',
        # big central arch and two side arches (dark openings)
        f'<path d="M {cx - 58} {ground} V {ground - 120} Q {cx} {ground - 190} {cx + 58} {ground - 120} V {ground} Z" fill="{dark}"/>',
        f'<path d="M {L + 38} {ground} V {ground - 80} Q {L + 68} {ground - 122} {L + 98} {ground - 80} V {ground} Z" fill="{dark}"/>',
        f'<path d="M {R - 98} {ground} V {ground - 80} Q {R - 68} {ground - 122} {R - 38} {ground - 80} V {ground} Z" fill="{dark}"/>',
        # small windows above the side arches
        f'<path d="M {L + 52} {ground - 150} V {ground - 172} Q {L + 68} {ground - 190} {L + 84} {ground - 172} V {ground - 150} Z" fill="{dark}" opacity="0.8"/>',
        f'<path d="M {R - 84} {ground - 150} V {ground - 172} Q {R - 68} {ground - 190} {R - 52} {ground - 172} V {ground - 150} Z" fill="{dark}" opacity="0.8"/>',
        # lattice band over the main arch
        f'<rect x="{cx - 80}" y="{ground - 212}" width="160" height="10" fill="{dark}" opacity="0.35"/>',
    ]
    # four turrets with domes and a little spike on top
    for tx, th in [(L + 14, 70), (cx - 92, 95), (cx + 92, 95), (R - 14, 70)]:
        top = ground - 228 - th
        parts += [
            f'<rect x="{tx - 18}" y="{top}" width="36" height="{th}" fill="{stone}"/>',
            f'<rect x="{tx - 22}" y="{top - 6}" width="44" height="8" fill="{shade}"/>',
            f'<path d="M {tx - 20} {top - 6} Q {tx - 20} {top - 44} {tx} {top - 52} Q {tx + 20} {top - 44} {tx + 20} {top - 6} Z" fill="{stone}"/>',
            f'<line x1="{tx}" y1="{top - 52}" x2="{tx}" y2="{top - 68}" stroke="{shade}" stroke-width="3"/>',
            f'<rect x="{tx - 6}" y="{top + 18}" width="12" height="26" rx="6" fill="{dark}" opacity="0.7"/>',
        ]
    return "\n".join(parts)


def _taj(x, ground, rng):
    """The Taj hotel next to the Gateway: long lit facade with a red central dome."""
    w, h = 470, 200
    out = [f'<rect x="{x}" y="{ground - h}" width="{w}" height="{h}" fill="#3B2A22"/>',
           f'<rect x="{x - 4}" y="{ground - h - 8}" width="{w + 8}" height="10" fill="#5A3F30"/>']
    for wy in range(ground - h + 14, ground - 10, 22):
        for wx in range(x + 12, x + w - 12, 20):
            if rng.random() < 0.7:
                cls = f' class="tw t{rng.randint(1, 4)}"' if rng.random() < 0.04 else ""
                out.append(f'<rect x="{wx}" y="{wy}" width="8" height="12" rx="3" fill="#FFCF7D"{cls}/>')
    cx = x + w / 2
    for dx in (-170, 170):                                     # small corner domes
        out.append(f'<path d="M {cx + dx - 26} {ground - h - 8} Q {cx + dx} {ground - h - 70} {cx + dx + 26} {ground - h - 8} Z" fill="#9C3B2E"/>')
    out += [f'<rect x="{cx - 60}" y="{ground - h - 40}" width="120" height="34" fill="#3B2A22"/>',
            f'<path d="M {cx - 58} {ground - h - 40} Q {cx} {ground - h - 150} {cx + 58} {ground - h - 40} Z" fill="#B0473A"/>',
            f'<line x1="{cx}" y1="{ground - h - 95}" x2="{cx}" y2="{ground - h - 118}" stroke="#E0A86A" stroke-width="3"/>']
    return "\n".join(out)


def _boat(x, y, cls):
    return (f'<g class="bob {cls}"><path d="M {x} {y} L {x + 70} {y} L {x + 58} {y + 14} L {x + 10} {y + 14} Z" fill="#0B1222"/>'
            f'<rect x="{x + 20}" y="{y - 14}" width="28" height="14" fill="#16213A"/>'
            f'<circle cx="{x + 34}" cy="{y - 18}" r="2.5" fill="#FFD27A"/>'
            f'<line x1="{x + 4}" y1="{y + 18}" x2="{x + 66}" y2="{y + 18}" stroke="#FFD27A" stroke-width="1.5" opacity="0.4"/></g>')


def skyline_svg(seed=7):
    rng = random.Random(seed)
    ground = 640                     # the waterfront (Apollo Bunder)
    stars = "\n".join(
        f'<circle cx="{rng.randint(0, W)}" cy="{rng.randint(0, 330)}" r="{rng.choice([0.8, 1, 1.3])}" '
        f'fill="#fff" class="tw t{rng.randint(1, 4)}" opacity="0.6"/>' for _ in range(60))
    city_back = _buildings(rng, (2, 10), ground, (90, 300), (40, 90), "#12203D", 0.22, 0.03, x0=-20, x1=W, ground=ground)
    city_left = _buildings(rng, (6, 20), ground, (60, 170), (60, 120), "#0B152B", 0.28, 0.04, x0=-20, x1=600, ground=ground)
    city_right = _buildings(rng, (6, 20), ground, (80, 200), (60, 110), "#0B152B", 0.28, 0.04, x0=1720, x1=W, ground=ground)
    gateway = _gateway(860, ground)
    taj = _taj(1200, ground, rng)
    shimmer = "\n".join(
        f'<rect x="{rng.randint(0, W)}" y="{rng.randint(ground + 30, 1060)}" width="{rng.randint(20, 120)}" height="2" '
        f'fill="#FFC56B" opacity="0.2" class="sh s{rng.randint(1, 3)}"/>' for _ in range(90))
    scene = f"{city_back}\n{city_left}\n{city_right}\n{taj}\n{gateway}"
    boats = _boat(300, 800, "b1") + _boat(1400, 860, "b2") + _boat(1650, 740, "b3")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMax slice">
<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#050A1A"/><stop offset="0.6" stop-color="#132447"/><stop offset="1" stop-color="#3A3560"/>
  </linearGradient>
  <linearGradient id="sea" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#1B2F55"/><stop offset="1" stop-color="#050A18"/>
  </linearGradient>
  <linearGradient id="stone" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#F3D29A"/><stop offset="1" stop-color="#D39A55"/>
  </linearGradient>
  <radialGradient id="glow" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="#FFC36B" stop-opacity="0.35"/><stop offset="1" stop-color="#FFC36B" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="moonglow" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="#FFF6DD" stop-opacity="0.25"/><stop offset="1" stop-color="#FFF6DD" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="haze" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#03060F" stop-opacity="0"/><stop offset="1" stop-color="#03060F" stop-opacity="0.6"/></linearGradient>
  <linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0.35"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
  <mask id="reflmask"><rect y="{ground}" width="{W}" height="{H - ground}" fill="url(#fade)"/></mask>
  <filter id="blur"><feGaussianBlur stdDeviation="3"/></filter>
</defs>
<style>
  .tw {{ animation: twinkle 5s ease-in-out infinite; }}
  .t1 {{ animation-delay: 0s }} .t2 {{ animation-delay: 1.3s; animation-duration: 7s }}
  .t3 {{ animation-delay: 2.6s; animation-duration: 4s }} .t4 {{ animation-delay: 3.9s; animation-duration: 9s }}
  @keyframes twinkle {{ 0%, 100% {{ opacity: 1 }} 50% {{ opacity: 0.2 }} }}
  .sh {{ animation: shimmer 6s ease-in-out infinite; }}
  .s2 {{ animation-delay: 2s }} .s3 {{ animation-delay: 4s }}
  @keyframes shimmer {{ 0%, 100% {{ opacity: 0.05; transform: translateX(0) }} 50% {{ opacity: 0.35; transform: translateX(16px) }} }}
  .bob {{ animation: bob 4s ease-in-out infinite; }}
  .b2 {{ animation-delay: 1.5s }} .b3 {{ animation-delay: 3s }}
  @keyframes bob {{ 0%, 100% {{ transform: translateY(0) }} 50% {{ transform: translateY(4px) }} }}
</style>
<rect width="{W}" height="{H}" fill="url(#sky)"/>
{stars}
<circle cx="1560" cy="170" r="120" fill="url(#moonglow)"/>
<circle cx="1560" cy="170" r="34" fill="#FFF3D6"/>
<ellipse cx="860" cy="{ground - 150}" rx="420" ry="260" fill="url(#glow)"/>
{scene}
<rect x="0" y="{ground}" width="{W}" height="16" fill="#2A2F45"/>
<rect x="0" y="{ground}" width="{W}" height="3" fill="#FFD27A" opacity="0.35"/>
<rect y="{ground + 16}" width="{W}" height="{H - ground - 16}" fill="url(#sea)"/>
<g mask="url(#reflmask)"><g filter="url(#blur)" transform="translate(0,{2 * ground + 32}) scale(1,-1)">{gateway}\n{taj}</g></g>
{shimmer}
{boats}
<rect y="{H - 320}" width="{W}" height="320" fill="url(#haze)"/>
</svg>"""


def skyline_css():
    """CSS that puts the animated skyline behind the whole page, with a dark layer so text stays readable."""
    svg64 = base64.b64encode(skyline_svg().encode()).decode()
    return f"""
.stApp {{
  background:
    linear-gradient(180deg, rgba(3,6,15,0.25) 0%, rgba(3,6,15,0.45) 45%, rgba(3,6,15,0.70) 100%),
    url("data:image/svg+xml;base64,{svg64}") center bottom / cover fixed,
    #03060F;
}}
"""
