#!/usr/bin/env python3
"""Builds the static SVG assets of the profile README.

    python .github/scripts/build_profile_assets.py

Writes assets/hero.svg, assets/principles.svg and assets/cards/*.svg.
Edit PROJECTS below and re-run to update the cards.
"""
import math
import random
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "assets"
CARDS = ASSETS / "cards"

SANS = "'Segoe UI', Ubuntu, 'Helvetica Neue', Arial, sans-serif"
MONO = "'Cascadia Code', 'JetBrains Mono', Consolas, 'Courier New', monospace"

BG0, BG1 = "#04080f", "#07131b"
INK, MUTED, DIM = "#e6edf3", "#8b98a9", "#3b4757"
GREEN, AMBER, RED, BLUE = "#22c55e", "#f59e0b", "#ef4444", "#3b82f6"


def e(s):
    return escape(str(s), {'"': "&quot;"})


# --------------------------------------------------------------------------
# HERO: a live plan-view of a city. A facility pings, isochrone rings spread,
# blocks light up by network distance (green / amber / red) and a route
# travels from a facade to the facility. Left side: name & rotating roles.
# --------------------------------------------------------------------------
def hero():
    W, H = 1200, 400
    rnd = random.Random(5253)

    # street grid on the right
    mx0, my0, mx1, my1 = 600, 22, 1178, 378
    road = 12
    cols, rows = 8, 5
    cw = (mx1 - mx0 - road * (cols + 1)) / cols
    ch = (my1 - my0 - road * (rows + 1)) / rows
    xs = [mx0 + road + i * (cw + road) for i in range(cols)]
    ys = [my0 + road + j * (ch + road) for j in range(rows)]

    # facility at an intersection near the middle
    fi, fj = 4, 2
    fx = xs[fi] - road / 2
    fy = ys[fj] - road / 2

    blocks = []
    for i, x in enumerate(xs):
        for j, y in enumerate(ys):
            cx, cy = x + cw / 2, y + ch / 2
            d = abs(cx - fx) + abs(cy - fy)
            blocks.append((i, j, x, y, d))
    dmax = max(b[4] for b in blocks)

    cycle = 9.0
    out = []
    out.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Baran Adsuna — urban planner and spatial AI engineer">')
    out.append(f"""<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{BG0}"/><stop offset="0.55" stop-color="#061510"/><stop offset="1" stop-color="{BG1}"/>
  </linearGradient>
  <linearGradient id="nameGrad" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#ffffff"/><stop offset="0.6" stop-color="#bbf7d0"/><stop offset="1" stop-color="#4ade80"/>
  </linearGradient>
  <linearGradient id="fadeL" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="{BG0}" stop-opacity="1"/><stop offset="1" stop-color="{BG0}" stop-opacity="0"/>
  </linearGradient>
  <radialGradient id="glowG" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="{GREEN}" stop-opacity="0.35"/><stop offset="1" stop-color="{GREEN}" stop-opacity="0"/>
  </radialGradient>
  <clipPath id="card"><rect width="{W}" height="{H}" rx="22"/></clipPath>
  <clipPath id="map"><rect x="{mx0}" y="{my0}" width="{mx1-mx0}" height="{my1-my0}" rx="14"/></clipPath>
  <filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3"/></filter>
  <style>
    .sans{{font-family:{SANS}}} .mono{{font-family:{MONO}}}
    .blk{{animation:lit {cycle}s ease-out infinite both}}
    @keyframes lit{{0%,8%{{fill-opacity:.07;stroke-opacity:.18}}18%{{fill-opacity:.62;stroke-opacity:.9}}78%{{fill-opacity:.5;stroke-opacity:.7}}96%,100%{{fill-opacity:.07;stroke-opacity:.18}}}}
    .ring{{animation:ring 3s ease-out infinite;transform-origin:{fx:.1f}px {fy:.1f}px}}
    @keyframes ring{{0%{{transform:scale(.05);opacity:.9}}100%{{transform:scale(1);opacity:0}}}}
    .route{{stroke-dasharray:900;stroke-dashoffset:900;animation:route {cycle}s ease-in-out infinite}}
    @keyframes route{{0%,30%{{stroke-dashoffset:900}}62%,85%{{stroke-dashoffset:0;opacity:1}}100%{{stroke-dashoffset:0;opacity:0}}}}
    .role{{opacity:0;animation:role 12s infinite}}
    @keyframes role{{0%{{opacity:0;transform:translateY(8px)}}3%,30%{{opacity:1;transform:translateY(0)}}33%,100%{{opacity:0;transform:translateY(-8px)}}}}
    .caret{{animation:blink 1s steps(1) infinite}} @keyframes blink{{50%{{opacity:0}}}}
    .scan{{animation:scan 6s linear infinite}} @keyframes scan{{0%{{transform:translateY(0)}}100%{{transform:translateY({my1-my0}px)}}}}
    .pulse{{animation:pulse 2s ease-in-out infinite;transform-box:fill-box;transform-origin:center}}
    @keyframes pulse{{50%{{transform:scale(1.35)}}}}
  </style>
</defs>""")
    out.append('<g clip-path="url(#card)">')
    out.append(f'<rect width="{W}" height="{H}" fill="url(#bg)"/>')
    # survey grid
    for gx in range(0, W, 40):
        out.append(f'<line x1="{gx}" y1="0" x2="{gx}" y2="{H}" stroke="{GREEN}" stroke-opacity=".045"/>')
    for gy in range(0, H, 40):
        out.append(f'<line x1="0" y1="{gy}" x2="{W}" y2="{gy}" stroke="{GREEN}" stroke-opacity=".045"/>')

    # ---- map
    out.append('<g clip-path="url(#map)">')
    out.append(f'<rect x="{mx0}" y="{my0}" width="{mx1-mx0}" height="{my1-my0}" fill="#0a1118"/>')
    for (i, j, x, y, d) in blocks:
        t = d / dmax
        col = GREEN if t < 0.36 else (AMBER if t < 0.68 else RED)
        delay = cycle * 0.02 + t * cycle * 0.30
        park = (i, j) in {(1, 3), (6, 1)}
        if park:
            out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{cw:.1f}" height="{ch:.1f}" rx="5" fill="#14532d" fill-opacity=".55" stroke="#22c55e" stroke-opacity=".35"/>')
            for _ in range(7):
                tx, ty = x + rnd.uniform(8, cw - 8), y + rnd.uniform(8, ch - 8)
                out.append(f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="{rnd.uniform(3,6):.1f}" fill="#22c55e" fill-opacity=".45"/>')
            continue
        out.append(f'<rect class="blk" style="animation-delay:{delay:.2f}s" x="{x:.1f}" y="{y:.1f}" width="{cw:.1f}" height="{ch:.1f}" rx="5" fill="{col}" stroke="{col}" stroke-width="1.2"/>')
        # building footprints (figure-ground)
        n = rnd.randint(2, 4)
        for k in range(n):
            bw = rnd.uniform(cw * 0.18, cw * 0.32)
            bh = rnd.uniform(ch * 0.25, ch * 0.42)
            bx = x + 5 + (cw - 10 - bw) * (k / max(n - 1, 1))
            by = y + 5 if k % 2 == 0 else y + ch - 5 - bh
            out.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="1.5" fill="#e6edf3" fill-opacity=".10"/>')
    # road centre lines
    for x in xs + [xs[-1] + cw + road]:
        cx = x - road / 2
        out.append(f'<line x1="{cx:.1f}" y1="{my0}" x2="{cx:.1f}" y2="{my1}" stroke="#94a3b8" stroke-opacity=".16" stroke-dasharray="4 6"/>')
    for y in ys + [ys[-1] + ch + road]:
        cy = y - road / 2
        out.append(f'<line x1="{mx0}" y1="{cy:.1f}" x2="{mx1}" y2="{cy:.1f}" stroke="#94a3b8" stroke-opacity=".16" stroke-dasharray="4 6"/>')
    # isochrone rings
    for k, dl in enumerate((0, 1, 2)):
        out.append(f'<circle class="ring" style="animation-delay:{dl}s" cx="{fx:.1f}" cy="{fy:.1f}" r="330" fill="none" stroke="{GREEN}" stroke-width="1.6"/>')
    # route: from the facade of a far block to the facility along the streets
    sx = xs[0] + cw  # east facade of block (0,4)
    sy = ys[4] + ch * 0.5
    r1x = xs[1] - road / 2
    r2y = ys[4] - road / 2
    path = f"M{sx:.1f},{sy:.1f} L{r1x:.1f},{sy:.1f} L{r1x:.1f},{r2y:.1f} L{xs[3]-road/2:.1f},{r2y:.1f} L{xs[3]-road/2:.1f},{fy:.1f} L{fx:.1f},{fy:.1f}"
    out.append(f'<path d="{path}" fill="none" stroke="#38bdf8" stroke-width="7" stroke-opacity=".18" stroke-linecap="round" stroke-linejoin="round"/>')
    out.append(f'<path class="route" d="{path}" fill="none" stroke="#7dd3fc" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')
    out.append(f'<circle r="5" fill="#e0f2fe"><animateMotion dur="{cycle}s" repeatCount="indefinite" keyPoints="0;0;1;1" keyTimes="0;0.3;0.62;1" calcMode="linear" path="{path}"/></circle>')
    out.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="4.5" fill="#7dd3fc" stroke="{BG0}" stroke-width="2"/>')
    # scanline
    out.append(f'<g class="scan"><rect x="{mx0}" y="{my0-30}" width="{mx1-mx0}" height="30" fill="url(#glowG)" opacity=".25"/><line x1="{mx0}" y1="{my0}" x2="{mx1}" y2="{my0}" stroke="{GREEN}" stroke-opacity=".35"/></g>')
    out.append('</g>')
    # facility marker
    out.append(f'<circle cx="{fx:.1f}" cy="{fy:.1f}" r="22" fill="url(#glowG)"/>')
    out.append(f'<g class="pulse"><circle cx="{fx:.1f}" cy="{fy:.1f}" r="9" fill="{BLUE}" stroke="#dbeafe" stroke-width="2.5"/></g>')
    out.append(f'<rect x="{mx0}" y="{my0}" width="{mx1-mx0}" height="{my1-my0}" rx="14" fill="none" stroke="{GREEN}" stroke-opacity=".35"/>')
    # map HUD
    out.append(f'<g class="mono" font-size="11" fill="{MUTED}">'
               f'<rect x="{mx0+12}" y="{my1-32}" width="232" height="22" rx="6" fill="{BG0}" fill-opacity=".85" stroke="{DIM}"/>'
               f'<circle cx="{mx0+25}" cy="{my1-21}" r="4" fill="{GREEN}"/><text x="{mx0+33}" y="{my1-17}">0–250 m</text>'
               f'<circle cx="{mx0+98}" cy="{my1-21}" r="4" fill="{AMBER}"/><text x="{mx0+106}" y="{my1-17}">–500 m</text>'
               f'<circle cx="{mx0+164}" cy="{my1-21}" r="4" fill="{RED}"/><text x="{mx0+172}" y="{my1-17}">&gt;500 m</text>'
               f'<rect x="{mx1-178}" y="{my0+10}" width="166" height="22" rx="6" fill="{BG0}" fill-opacity=".85" stroke="{DIM}"/>'
               f'<text x="{mx1-166}" y="{my0+25}"><tspan fill="{GREEN}">●</tspan> dijkstra · EPSG:5253</text></g>')
    # fade map into text side
    out.append(f'<rect x="{mx0-40}" y="0" width="60" height="{H}" fill="url(#fadeL)"/>')

    # ---- text side
    out.append(f'<g class="mono" font-size="13" fill="{GREEN}"><text x="56" y="78" letter-spacing="2">URBAN PLANNING  ×  SPATIAL AI</text></g>')
    out.append(f'<text class="sans" x="52" y="150" font-size="64" font-weight="800" fill="url(#nameGrad)" letter-spacing="-1">Baran Adsuna</text>')
    out.append(f'<text class="sans" x="56" y="188" font-size="20" fill="{INK}" fill-opacity=".86">Urban &amp; Regional Planner · PyQGIS &amp; GeoAI Engineer</text>')
    roles = [
        "building QGIS 3 &amp; 4 plugins",
        "routing 15-minute cities",
        "bridging LLMs &lt;&gt; GIS over MCP",
        "turning planning rules into code",
    ]
    per = 12 / len(roles)
    out.append(f'<rect x="56" y="214" width="420" height="40" rx="9" fill="#0b1620" stroke="{DIM}"/>')
    out.append(f'<text class="mono" x="72" y="240" font-size="16" fill="{GREEN}">$</text>')
    for k, r in enumerate(roles):
        out.append(f'<text class="mono role" style="animation-delay:{k*per:.1f}s;animation-duration:{12}s" x="90" y="240" font-size="16" fill="{INK}">{r}<tspan class="caret" fill="{GREEN}"> ▍</tspan></text>')
    # chips
    chips = [("İzmir, TR", GREEN), ("Dokuz Eylül University", "#38bdf8"), ("QGIS 3 · 4", "#a3e635")]
    cx = 56
    for label, c in chips:
        w = 18 + len(label) * 8.1
        out.append(f'<rect x="{cx}" y="290" width="{w:.0f}" height="28" rx="14" fill="{c}" fill-opacity=".10" stroke="{c}" stroke-opacity=".5"/>')
        out.append(f'<text class="sans" x="{cx + w/2:.0f}" y="309" font-size="13.5" text-anchor="middle" fill="{c}">{e(label)}</text>')
        cx += w + 10
    out.append(f'<text class="mono" x="56" y="356" font-size="12" fill="{MUTED}">38.42° N  27.14° E   ·   TUREF / TM30   ·   open source, GPL-2.0+</text>')
    out.append('</g>')
    out.append(f'<rect x=".75" y=".75" width="{W-1.5}" height="{H-1.5}" rx="22" fill="none" stroke="{GREEN}" stroke-opacity=".35" stroke-width="1.5"/>')
    out.append('</svg>')
    return "\n".join(out)


# --------------------------------------------------------------------------
# PROJECT CARDS
# --------------------------------------------------------------------------
PROJECTS = [
    # slug, title, kind, version, accent, motif, lines, tags
    ("yesil_alan_erisimi", "Accessibility Analysis", "QGIS PLUGIN", "v5.3.0", GREEN, "rings",
     ["15-minute city walkability isochrones, closest road-facing",
      "facade snapping, pedshed ratio and P-median capacity."],
     ["Dijkstra", "Isochrones", "5 languages"]),
    ("01_qgis_lite_agent_mcp", "QGIS Lite Agent · MCP", "AI BRIDGE", "", "#a78bfa", "nodes",
     ["Low-token AI agent bridge for QGIS with per-layer",
      "privacy, an AST sandbox and native .model3 export."],
     ["MCP", "LLM", "AST sandbox"]),
    ("street_view_pip", "Street View Navigator", "QGIS PLUGIN", "v1.4.2", "#38bdf8", "cone",
     ["Drag-and-drop Pegman with a resizable Picture-in-Picture",
      "Street View, live FOV cone and field observation log."],
     ["WebView2", "Qt6", "PiP"]),
    ("planoria", "Planoria", "3D WEB STUDIO", "v2.3.1", "#f472b6", "iso",
     ["3D urban zoning, Blender GLB architecture and",
      "microclimate studio connected to QGIS."],
     ["3D", "GLB", "Microclimate"]),
    ("AkilliBolgelemeAraci", "Smart Zoning", "QGIS PLUGIN", "v1.9.3", "#fb923c", "hatch",
     ["Zoning and multi-hazard vulnerability suite: 9 strategy",
      "presets, data-driven SWOT and A3/A1 synthesis plates."],
     ["Ward clustering", "Hazards", "SWOT"]),
    ("terra_trace", "TerraTrace", "GEOAI · IMAGERY", "", "#84cc16", "trees",
     ["Building footprint orthogonalization and tree crown",
      "delineation from RGB and multispectral imagery."],
     ["Remote sensing", "Footprints", "Canopy"]),
    ("mpyy_donati_analiz", "MPYY Facility Audit", "QGIS PLUGIN", "v2.1.0", "#facc15", "grid",
     ["MPYY Annex-2 infrastructure compliance with E2SFCA",
      "network accessibility and binary parcel splitting."],
     ["MPYY", "E2SFCA", "Parcels"]),
    ("layer_tree_packager", "Layer Tree Packager", "QGIS PLUGIN", "v1.1.1", "#2dd4bf", "stack",
     ["Packs a whole layer tree into one GeoPackage — groups,",
      "order and QML styles come back on drag-and-drop."],
     ["GeoPackage", "QML", "6 languages"]),
    ("doluluk_bosluk_analizi", "Figure-Ground Analyzer", "QGIS PLUGIN", "v1.2.2", "#e5e7eb", "nolli",
     ["Solid-void ratios, Nolli morphology and building",
      "coverage (BCR / TAKS) aggregated per planning zone."],
     ["Nolli", "TAKS", "Spatial index"]),
]


def motif(kind, x0, y0, w, h, c, rnd):
    """A small animated illustration in the card's right corner."""
    cx, cy = x0 + w / 2, y0 + h / 2
    o = []
    if kind == "rings":
        for k in range(3):
            o.append(f'<circle cx="{cx}" cy="{cy}" r="60" fill="none" stroke="{c}" stroke-width="1.5" style="transform-origin:{cx}px {cy}px;animation:mr 3s ease-out {k}s infinite"/>')
        o.append(f'<circle cx="{cx}" cy="{cy}" r="6" fill="{BLUE}" stroke="#dbeafe" stroke-width="2"/>')
    elif kind == "nodes":
        pts = [(cx + 52 * math.cos(a), cy + 52 * math.sin(a)) for a in [i * math.pi / 3 for i in range(6)]]
        for (px, py) in pts:
            o.append(f'<line x1="{cx}" y1="{cy}" x2="{px:.1f}" y2="{py:.1f}" stroke="{c}" stroke-opacity=".45" stroke-dasharray="3 4"><animate attributeName="stroke-dashoffset" from="14" to="0" dur="1s" repeatCount="indefinite"/></line>')
        for k, (px, py) in enumerate(pts):
            o.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="5" fill="{c}" fill-opacity=".8" style="animation:blinkd 2.4s {k*0.4:.1f}s infinite"/>')
        o.append(f'<rect x="{cx-14}" y="{cy-14}" width="28" height="28" rx="7" fill="{c}" fill-opacity=".25" stroke="{c}"/>')
    elif kind == "cone":
        o.append(f'<g style="transform-origin:{cx}px {cy+30}px;animation:sweep 4s ease-in-out infinite alternate"><path d="M{cx},{cy+30} L{cx-40},{cy-45} A86,86 0 0 1 {cx+40},{cy-45} Z" fill="{c}" fill-opacity=".18" stroke="{c}" stroke-opacity=".6"/></g>')
        o.append(f'<line x1="{x0}" y1="{cy+30}" x2="{x0+w}" y2="{cy+30}" stroke="#38bdf8" stroke-opacity=".45" stroke-width="3"/>')
        o.append(f'<circle cx="{cx}" cy="{cy+30}" r="7" fill="#fbbf24" stroke="{BG0}" stroke-width="2"/>')
    elif kind == "iso":
        for k, hgt in enumerate((50, 80, 36)):
            bx = cx - 50 + k * 34
            by = cy + 45 - k * 8
            o.append(f'<g style="animation:rise 3s ease-in-out {k*0.3:.1f}s infinite alternate;transform-box:fill-box;transform-origin:bottom">'
                     f'<path d="M{bx},{by} l18,-10 l18,10 l0,-{hgt} l-18,-10 l-18,10 Z" fill="{c}" fill-opacity=".25" stroke="{c}" stroke-opacity=".8"/>'
                     f'<path d="M{bx},{by-hgt} l18,-10 l18,10 l-18,10 Z" fill="{c}" fill-opacity=".5"/></g>')
    elif kind == "hatch":
        o.append(f'<defs><pattern id="h{rnd.randint(0,99999)}" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="8" stroke="{c}" stroke-opacity=".6" stroke-width="2"/></pattern></defs>')
        pid = o[-1].split('id="')[1].split('"')[0]
        o.append(f'<path d="M{cx-60},{cy+40} Q{cx-30},{cy-60} {cx+10},{cy-20} T{cx+60},{cy-40} L{cx+60},{cy+40} Z" fill="url(#{pid})" stroke="{c}"/>')
        o.append(f'<path d="M{cx-62},{cy+10} C{cx-20},{cy-10} {cx+10},{cy+40} {cx+62},{cy}" fill="none" stroke="{RED}" stroke-width="2.5" stroke-dasharray="8 5"><animate attributeName="stroke-dashoffset" from="26" to="0" dur="1.2s" repeatCount="indefinite"/></path>')
    elif kind == "trees":
        for _ in range(9):
            tx, ty = cx + rnd.uniform(-55, 55), cy + rnd.uniform(-40, 40)
            o.append(f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="{rnd.uniform(8,14):.1f}" fill="{c}" fill-opacity=".18" stroke="{c}" stroke-dasharray="3 3"/>')
        o.append(f'<rect x="{cx-22}" y="{cy-16}" width="44" height="32" fill="none" stroke="#e6edf3" stroke-opacity=".8" stroke-width="1.5"/>')
        o.append(f'<path d="M{cx-26},{cy-12} l6,-8 l40,4 l4,30 l-46,-2 Z" fill="none" stroke="#f87171" stroke-opacity=".7" stroke-dasharray="2 3"><animate attributeName="opacity" values="1;0;1" dur="2.4s" repeatCount="indefinite"/></path>')
    elif kind == "grid":
        for i in range(4):
            for j in range(3):
                bx, by = cx - 58 + i * 30, cy - 42 + j * 30
                ok = rnd.random() > 0.3
                col = GREEN if ok else RED
                o.append(f'<rect x="{bx}" y="{by}" width="24" height="24" rx="3" fill="{col}" fill-opacity=".18" stroke="{col}" stroke-opacity=".7" style="animation:blinkd 3s {(i+j)*0.25:.2f}s infinite"/>')
        o.append(f'<line x1="{cx-60}" y1="{cy-45}" x2="{cx+60}" y2="{cy+45}" stroke="{c}" stroke-width="2" stroke-dasharray="5 4"/>')
    elif kind == "stack":
        for k in range(4):
            yy = cy + 30 - k * 18
            o.append(f'<path d="M{cx},{yy-14} L{cx+52},{yy} L{cx},{yy+14} L{cx-52},{yy} Z" fill="{c}" fill-opacity="{0.08+k*0.08:.2f}" stroke="{c}" stroke-opacity=".8" style="animation:float 3s ease-in-out {k*0.25:.2f}s infinite alternate"/>')
    elif kind == "nolli":
        for i in range(6):
            for j in range(5):
                if rnd.random() > 0.45:
                    o.append(f'<rect x="{cx-60+i*20}" y="{cy-50+j*20}" width="{rnd.choice((14,18))}" height="{rnd.choice((12,18))}" fill="{c}" fill-opacity=".75"/>')
    return "\n".join(o)


def card(p, wide=False):
    slug, title, kind, ver, c, mot, lines, tags = p
    W, H = (1200, 210) if wide else (600, 210)
    rnd = random.Random(slug)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{e(title)}">']
    o.append(f"""<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#08101a"/><stop offset="1" stop-color="#050a10"/></linearGradient>
  <radialGradient id="halo" cx="0.85" cy="0.5" r="0.6"><stop offset="0" stop-color="{c}" stop-opacity=".16"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>
  <clipPath id="clip"><rect width="{W}" height="{H}" rx="16"/></clipPath>
  <style>
    .sans{{font-family:{SANS}}} .mono{{font-family:{MONO}}}
    @keyframes mr{{0%{{transform:scale(.1);opacity:.9}}100%{{transform:scale(1);opacity:0}}}}
    @keyframes blinkd{{0%,100%{{opacity:.35}}50%{{opacity:1}}}}
    @keyframes sweep{{from{{transform:rotate(-35deg)}}to{{transform:rotate(35deg)}}}}
    @keyframes rise{{from{{transform:scaleY(.85)}}to{{transform:scaleY(1.05)}}}}
    @keyframes float{{from{{transform:translateY(0)}}to{{transform:translateY(-6px)}}}}
  </style>
</defs>""")
    o.append('<g clip-path="url(#clip)">')
    o.append(f'<rect width="{W}" height="{H}" fill="url(#bg)"/>')
    o.append(f'<rect width="{W}" height="{H}" fill="url(#halo)"/>')
    for gx in range(0, W, 30):
        o.append(f'<line x1="{gx}" y1="0" x2="{gx}" y2="{H}" stroke="{c}" stroke-opacity=".035"/>')
    o.append(f'<rect x="0" y="0" width="5" height="{H}" fill="{c}"/>')
    mw = 180
    o.append(motif(mot, W - mw - 20, 15, mw, H - 30, c, rnd))
    o.append(f'<text class="mono" x="34" y="42" font-size="12" letter-spacing="1.5" fill="{c}">{e(kind)}</text>')
    if ver:
        vx = 34 + len(kind) * 8.9 + 14
        o.append(f'<rect x="{vx:.0f}" y="28" width="{len(ver)*8+16}" height="20" rx="10" fill="{c}" fill-opacity=".14"/>')
        o.append(f'<text class="mono" x="{vx + (len(ver)*8+16)/2:.0f}" y="42" font-size="11.5" text-anchor="middle" fill="{c}">{e(ver)}</text>')
    o.append(f'<text class="sans" x="32" y="84" font-size="{30 if wide else 27}" font-weight="700" fill="{INK}">{e(title)}</text>')
    for k, ln in enumerate(lines):
        o.append(f'<text class="sans" x="34" y="{116 + k*22}" font-size="15" fill="{MUTED}">{e(ln)}</text>')
    tx = 34
    for t in tags:
        w = 18 + len(t) * 7.4
        o.append(f'<rect x="{tx:.0f}" y="166" width="{w:.0f}" height="24" rx="6" fill="#111c27" stroke="{DIM}"/>')
        o.append(f'<text class="mono" x="{tx + w/2:.0f}" y="182" font-size="11.5" text-anchor="middle" fill="{INK}" fill-opacity=".8">{e(t)}</text>')
        tx += w + 8
    o.append(f'<text class="mono" x="{W - 24}" y="{H - 16}" font-size="11" text-anchor="end" fill="{MUTED}" fill-opacity=".7">{e(slug)} ↗</text>')
    o.append('</g>')
    o.append(f'<rect x=".75" y=".75" width="{W-1.5}" height="{H-1.5}" rx="16" fill="none" stroke="{c}" stroke-opacity=".28" stroke-width="1.5"/>')
    o.append('</svg>')
    return "\n".join(o)


# --------------------------------------------------------------------------
# PRINCIPLES strip
# --------------------------------------------------------------------------
PRINCIPLES = [
    ("01", "Zero hallucination", ["Every metric comes from", "real geometries."], GREEN),
    ("02", "Real DOIs", ["Every citation checked", "against Crossref."], "#38bdf8"),
    ("03", "No orphan analysis", ["Each result feeds a", "planning synthesis."], "#a78bfa"),
    ("04", "EPSG:5253", ["Distances and areas", "in TUREF / TM30."], AMBER),
    ("05", "Human judgment", ["Weights and thresholds", "stay the planner's call."], "#f472b6"),
]


def principles():
    W, H = 1200, 150
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Five working principles">']
    o.append(f'<style>.sans{{font-family:{SANS}}} .mono{{font-family:{MONO}}} .t{{animation:glow 5s ease-in-out infinite}} @keyframes glow{{0%,100%{{stroke-opacity:.25}}10%{{stroke-opacity:.9}}20%{{stroke-opacity:.25}}}}</style>')
    gap = 14
    w = (W - gap * 4) / 5
    for k, (n, title, lines, c) in enumerate(PRINCIPLES):
        x = k * (w + gap)
        o.append(f'<rect class="t" style="animation-delay:{k:.0f}s" x="{x+1:.1f}" y="1" width="{w-2:.1f}" height="{H-2}" rx="14" fill="#07101a" stroke="{c}" stroke-width="1.5"/>')
        o.append(f'<text class="mono" x="{x+20:.1f}" y="36" font-size="13" fill="{c}">{n}</text>')
        o.append(f'<line x1="{x+46:.1f}" y1="31" x2="{x+w-20:.1f}" y2="31" stroke="{c}" stroke-opacity=".25"/>')
        o.append(f'<text class="sans" x="{x+20:.1f}" y="70" font-size="19" font-weight="700" fill="{INK}">{e(title)}</text>')
        for i, ln in enumerate(lines):
            o.append(f'<text class="sans" x="{x+20:.1f}" y="{98+i*20}" font-size="14" fill="{MUTED}">{e(ln)}</text>')
    o.append('</svg>')
    return "\n".join(o)


def divider():
    W, H = 1200, 24
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            f'<defs><linearGradient id="g" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{W}" y2="0"><stop offset="0" stop-color="{GREEN}" stop-opacity="0"/><stop offset=".5" stop-color="{GREEN}" stop-opacity=".7"/><stop offset="1" stop-color="#38bdf8" stop-opacity="0"/></linearGradient></defs>'
            f'<line x1="0" y1="12" x2="{W}" y2="12" stroke="url(#g)" stroke-width="1.5"/>'
            f'<circle cy="12" r="3.5" fill="#bbf7d0"><animate attributeName="cx" from="0" to="{W}" dur="6s" repeatCount="indefinite"/><animate attributeName="opacity" values="0;1;1;0" dur="6s" repeatCount="indefinite"/></circle>'
            f'</svg>')


def main():
    CARDS.mkdir(parents=True, exist_ok=True)
    (ASSETS / "hero.svg").write_text(hero(), encoding="utf-8")
    (ASSETS / "principles.svg").write_text(principles(), encoding="utf-8")
    (ASSETS / "divider.svg").write_text(divider(), encoding="utf-8")
    for k, p in enumerate(PROJECTS):
        (CARDS / f"{p[0]}.svg").write_text(card(p, wide=(k == 0)), encoding="utf-8")
    print("assets written:", len(PROJECTS) + 3)


if __name__ == "__main__":
    main()
