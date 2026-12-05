import os
import html

WORK_DIR = "/Users/robgale/.gemini/antigravity/scratch/victoria-place-stitch"
OUT_DIR = os.path.join(WORK_DIR, "output")
os.makedirs(OUT_DIR, exist_ok=True)

# Coordinate constants
MARGIN_X = 70
HOUSE_W = 360
NUM_HOUSES = 6
TOTAL_W = MARGIN_X * 2 + HOUSE_W * NUM_HOUSES  # 2300
TOTAL_H = 700

# Ink & Watercolor Wash Palette
INK = "#2B2825"
INK_SOFT = "#5A534C"
SKY_TOP = "#E8EEF2"
SKY_BOT = "#F7F5F0"
STUCCO_UPPER = "#F7F5F0"
STUCCO_UPPER_SHADE = "#EAE6DE"
STUCCO_GROUND = "#EDE2DC"
STUCCO_GROUND_LINE = "#D5C6BE"
PLINTH_STONE = "#D9B99B"
PLINTH_DARK = "#B89578"
DOOR_BLUE = "#1E467A"
DOOR_BLUE_DARK = "#143159"
DOOR_GOLD = "#C9A64B"
IRON = "#222426"
GOLD_MEDALLION = "#C9AD5A"
WINDOW_GLASS = "#43515E"
WINDOW_REFLECT = "#7E92A3"
WINDOW_CURTAIN = "#E8E4DC"
STEP_STONE = "#5B5651"
PAVEMENT = "#8A8279"
ROAD = "#3E3B39"
YELLOW_LINE = "#D6A83A"


def svg_defs():
    return f"""  <defs>
    <linearGradient id="skyGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{SKY_TOP}"/>
      <stop offset="100%" stop-color="{SKY_BOT}"/>
    </linearGradient>
    <linearGradient id="duskSkyGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#192338"/>
      <stop offset="55%" stop-color="#3B4566"/>
      <stop offset="100%" stop-color="#8C6B6E"/>
    </linearGradient>
    <radialGradient id="lampGlowGrad" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#FFF4C2" stop-opacity="0.95"/>
      <stop offset="40%" stop-color="#F7C45F" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="#F7C45F" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="upperWallGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#FAF9F5"/>
      <stop offset="70%" stop-color="{STUCCO_UPPER}"/>
      <stop offset="100%" stop-color="{STUCCO_UPPER_SHADE}"/>
    </linearGradient>
    <linearGradient id="groundWallGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#F2E9E4"/>
      <stop offset="100%" stop-color="{STUCCO_GROUND}"/>
    </linearGradient>
    <linearGradient id="glassGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{WINDOW_REFLECT}"/>
      <stop offset="45%" stop-color="{WINDOW_GLASS}"/>
      <stop offset="100%" stop-color="#2B3640"/>
    </linearGradient>
    <radialGradient id="warmLightGrad" cx="50%" cy="55%" r="65%">
      <stop offset="0%" stop-color="#FFF2BD"/>
      <stop offset="55%" stop-color="#F7C45F"/>
      <stop offset="100%" stop-color="#C97D2E"/>
    </radialGradient>
    <linearGradient id="roadGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#4A4643"/>
      <stop offset="100%" stop-color="#322F2D"/>
    </linearGradient>
    <filter id="softShadow" x="-10%" y="-10%" width="120%" height="130%">
      <feDropShadow dx="0" dy="3" stdDeviation="2.5" flood-color="#1E1B18" flood-opacity="0.18"/>
    </filter>
    <filter id="paperGrain" x="0%" y="0%" width="100%" height="100%">
      <feTurbulence type="fractalNoise" baseFrequency="0.65" numOctaves="3" result="noise"/>
      <feColorMatrix type="matrix" values="1 0 0 0 0  0 1 0 0 0  0 0 1 0 0  0 0 0 0.035 0" in="noise" result="coloredNoise"/>
      <feComposite operator="in" in2="SourceGraphic"/>
    </filter>
  </defs>"""


def draw_sash_window_top(cx, y, w=56, h=76, open_sash=False, light_class="room-light room-light--soft"):
    x = cx - w / 2
    parts = [
        # Outer stone reveal & sill
        f'<rect x="{x-3}" y="{y-3}" width="{w+6}" height="{h+6}" fill="#DFDBD2" stroke="{INK}" stroke-width="1.2"/>',
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#glassGrad)" stroke="{INK}" stroke-width="1.2"/>',
        f'<rect class="{light_class}" x="{x+1}" y="{y+1}" width="{w-2}" height="{h-2}" fill="url(#warmLightGrad)"/>',
        # Subtle interior curtain/depth
        f'<rect x="{x+2}" y="{y+2}" width="{w-4}" height="{h*0.46}" fill="{WINDOW_CURTAIN}" opacity="0.22"/>',
        # Outer sash frame
        f'<rect x="{x+2}" y="{y+2}" width="{w-4}" height="{h-4}" fill="none" stroke="#F7F5F0" stroke-width="2.5"/>',
        # Meeting rail
        f'<line x1="{x}" y1="{y+h*0.5}" x2="{x+w}" y2="{y+h*0.5}" stroke="#F7F5F0" stroke-width="3"/>',
        f'<line x1="{x}" y1="{y+h*0.5}" x2="{x+w}" y2="{y+h*0.5}" stroke="{INK}" stroke-width="0.9"/>',
    ]
    # 6-over-6 glazing bars
    for frac in (0.33, 0.67):
        gx = x + w * frac
        parts.append(f'<line x1="{gx}" y1="{y+2}" x2="{gx}" y2="{y+h-2}" stroke="#F7F5F0" stroke-width="1.5"/>')
    for frac in (0.25, 0.75):
        gy = y + h * frac
        parts.append(f'<line x1="{x+2}" y1="{gy}" x2="{x+w-2}" y2="{gy}" stroke="#F7F5F0" stroke-width="1.5"/>')
    if open_sash:
        # Lower sash raised slightly leaving dark gap
        parts.append(f'<rect x="{x+2}" y="{y+h-14}" width="{w-4}" height="12" fill="#1D2329" opacity="0.85"/>')
    # Stone sill
    parts.append(f'<rect x="{x-5}" y="{y+h+1}" width="{w+10}" height="6" fill="#E6E1D8" stroke="{INK}" stroke-width="1.1"/>')
    return "\n    ".join(parts)


def draw_first_floor_window(cx, y, w=62, h=116):
    x = cx - w / 2
    parts = [
        # Molded pediment / entablature above window
        f'<rect x="{x-10}" y="{y-16}" width="{w+20}" height="6" fill="#F2EFE8" stroke="{INK}" stroke-width="1.2" filter="url(#softShadow)"/>',
        f'<rect x="{x-7}" y="{y-10}" width="{w+14}" height="8" fill="#EAE5DC" stroke="{INK}" stroke-width="1.1"/>',
        # Console brackets left & right
        f'<rect x="{x-8}" y="{y-2}" width="7" height="14" fill="#E3DDD3" stroke="{INK}" stroke-width="1"/>',
        f'<rect x="{x+w+1}" y="{y-2}" width="7" height="14" fill="#E3DDD3" stroke="{INK}" stroke-width="1"/>',
        # Window surround
        f'<rect x="{x-3}" y="{y-2}" width="{w+6}" height="{h+2}" fill="#DFDBD2" stroke="{INK}" stroke-width="1.2"/>',
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#glassGrad)" stroke="{INK}" stroke-width="1.2"/>',
        f'<rect class="room-light" x="{x+1}" y="{y+1}" width="{w-2}" height="{h-2}" fill="url(#warmLightGrad)"/>',
        f'<rect x="{x+2}" y="{y+2}" width="{w-4}" height="{h-4}" fill="none" stroke="#F7F5F0" stroke-width="2.5"/>',
        f'<rect x="{x+4}" y="{y+4}" width="{w*0.26}" height="{h-8}" fill="{WINDOW_CURTAIN}" opacity="0.24"/>',
        f'<rect x="{x+w-4-w*0.26}" y="{y+4}" width="{w*0.26}" height="{h-8}" fill="{WINDOW_CURTAIN}" opacity="0.24"/>',
    ]
    # Vertical & horizontal glazing bars
    parts.append(f'<line x1="{cx}" y1="{y+2}" x2="{cx}" y2="{y+h-2}" stroke="#F7F5F0" stroke-width="2"/>')
    for frac in (0.28, 0.56, 0.80):
        gy = y + h * frac
        parts.append(f'<line x1="{x+2}" y1="{gy}" x2="{x+w-2}" y2="{gy}" stroke="#F7F5F0" stroke-width="1.6"/>')
    return "\n    ".join(parts)


def draw_balcony(x0, x1, y_deck=386):
    bw = x1 - x0
    bh = 46
    y_top = y_deck - bh
    parts = [
        # Cast-iron balcony shadow on wall
        f'<rect x="{x0}" y="{y_deck+6}" width="{bw}" height="10" fill="#2A2420" opacity="0.18"/>',
        # Balcony deck slab
        f'<rect x="{x0-4}" y="{y_deck}" width="{bw+8}" height="8" fill="#EAE5DC" stroke="{INK}" stroke-width="1.3"/>',
    ]
    # Support brackets underneath
    num_brackets = 4
    for i in range(num_brackets):
        bx = x0 + 18 + i * ((bw - 36) / (num_brackets - 1))
        parts.append(f'<path d="M {bx-4} {y_deck+8} L {bx+4} {y_deck+8} L {bx+2} {y_deck+26} L {bx-2} {y_deck+26} Z" fill="{IRON}" stroke="{INK}" stroke-width="0.9"/>')
    # Ornate wrought-iron railing panels with gold rosette medallions
    parts.append(f'<rect x="{x0}" y="{y_top}" width="{bw}" height="{bh}" fill="none" stroke="{IRON}" stroke-width="2.2"/>')
    parts.append(f'<line x1="{x0}" y1="{y_top+6}" x2="{x1}" y2="{y_top+6}" stroke="{IRON}" stroke-width="1.4"/>')
    num_panels = max(6, int(round(bw / 36)))
    pw = bw / num_panels
    for i in range(num_panels):
        px = x0 + i * pw
        pcx = px + pw / 2
        pcy = y_top + 6 + (bh - 6) / 2
        parts.append(f'<line x1="{px}" y1="{y_top}" x2="{px}" y2="{y_deck}" stroke="{IRON}" stroke-width="1.5"/>')
        parts.append(f'<circle cx="{pcx:.1f}" cy="{pcy:.1f}" r="11" fill="none" stroke="{GOLD_MEDALLION}" stroke-width="1.6"/>')
        parts.append(f'<circle cx="{pcx:.1f}" cy="{pcy:.1f}" r="4.5" fill="{GOLD_MEDALLION}" opacity="0.85" stroke="{IRON}" stroke-width="0.8"/>')
        parts.append(f'<line x1="{pcx-11:.1f}" y1="{pcy:.1f}" x2="{pcx+11:.1f}" y2="{pcy:.1f}" stroke="{IRON}" stroke-width="0.9"/>')
        parts.append(f'<line x1="{pcx:.1f}" y1="{pcy-11:.1f}" x2="{pcx:.1f}" y2="{pcy+11:.1f}" stroke="{IRON}" stroke-width="0.9"/>')
    return "\n    ".join(parts)


def draw_portico_and_door(cx, y_top=414, has_wreath=False):
    pw = 114
    x0 = cx - pw / 2
    door_w = 54
    door_h = 132
    dx0 = cx - door_w / 2
    dy0 = y_top + 28
    parts = [
        # Portico entablature (top)
        f'<rect x="{x0-4}" y="{y_top}" width="{pw+8}" height="18" fill="#F2EFE8" stroke="{INK}" stroke-width="1.3" filter="url(#softShadow)"/>',
        f'<line x1="{x0-2}" y1="{y_top+7}" x2="{x0+pw+2}" y2="{y_top+7}" stroke="{INK_SOFT}" stroke-width="0.9"/>',
        # Recessed doorway shadow
        f'<rect x="{dx0-6}" y="{y_top+18}" width="{door_w+12}" height="{door_h+10}" fill="#D6CFC8" stroke="{INK}" stroke-width="1.1"/>',
        # Fanlight / transom above door
        f'<rect x="{dx0}" y="{y_top+20}" width="{door_w}" height="12" fill="#D9E2E8" stroke="{INK}" stroke-width="1"/>',
        f'<rect class="room-light" x="{dx0+1}" y="{y_top+21}" width="{door_w-2}" height="10" fill="url(#warmLightGrad)"/>',
        # Blue 6-panel door
        f'<rect x="{dx0}" y="{dy0+4}" width="{door_w}" height="{door_h-4}" fill="{DOOR_BLUE}" stroke="{INK}" stroke-width="1.3"/>',
    ]
    # 6 panels
    col_w = 18
    for c_off in (6, 30):
        for r_off, rh in ((12, 26), (46, 42), (96, 22)):
            parts.append(f'<rect x="{dx0+c_off}" y="{dy0+4+r_off}" width="{col_w}" height="{rh}" fill="{DOOR_BLUE}" stroke="{DOOR_BLUE_DARK}" stroke-width="1.3"/>')
    # Brass letterbox & knob
    parts.append(f'<rect x="{cx-7}" y="{dy0+72}" width="14" height="4.5" fill="{DOOR_GOLD}" stroke="{INK}" stroke-width="0.6"/>')
    parts.append(f'<circle cx="{cx+18}" cy="{dy0+68}" r="2.5" fill="{DOOR_GOLD}" stroke="{INK}" stroke-width="0.6"/>')
    if has_wreath:
        parts.append(f'<circle cx="{cx}" cy="{dy0+32}" r="11" fill="none" stroke="#2F5E38" stroke-width="5"/>')
        parts.append(f'<circle cx="{cx}" cy="{dy0+42}" r="2.5" fill="#B8322E"/>')

    # Left & Right Doric/Tuscan columns
    for col_cx in (x0 + 14, x0 + pw - 14):
        parts.append(f'<rect x="{col_cx-11}" y="{y_top+18}" width="22" height="7" fill="#EAE5DC" stroke="{INK}" stroke-width="1.1"/>')
        parts.append(f'<rect x="{col_cx-8}" y="{y_top+25}" width="16" height="127" fill="#F4F1EA" stroke="{INK}" stroke-width="1.2"/>')
        parts.append(f'<line x1="{col_cx-4}" y1="{y_top+25}" x2="{col_cx-4}" y2="{y_top+152}" stroke="{INK_SOFT}" stroke-width="0.6" opacity="0.5"/>')
        parts.append(f'<rect x="{col_cx-11}" y="{y_top+152}" width="22" height="8" fill="#DFD9CE" stroke="{INK}" stroke-width="1.1"/>')

    # Stone steps (4 steps down to pavement y=624)
    step_y0 = y_top + 160
    for s in range(4):
        sw = pw + s * 4
        sx = cx - sw / 2
        sy = step_y0 + s * 12
        parts.append(f'<rect x="{sx}" y="{sy}" width="{sw}" height="12" fill="{STEP_STONE}" stroke="{INK}" stroke-width="1.1"/>')
        parts.append(f'<line x1="{sx}" y1="{sy+2}" x2="{sx+sw}" y2="{sy+2}" stroke="#878078" stroke-width="1.2"/>')
    return "\n    ".join(parts)


def draw_ground_window(cx, y_top=444, style="standard"):
    w, h = 64, 114
    x = cx - w / 2
    parts = [
        f'<rect x="{x-3}" y="{y_top-3}" width="{w+6}" height="{h+6}" fill="#DFDBD2" stroke="{INK}" stroke-width="1.2"/>',
        f'<rect x="{x}" y="{y_top}" width="{w}" height="{h}" fill="url(#glassGrad)" stroke="{INK}" stroke-width="1.2"/>',
        f'<rect class="room-light" x="{x+1}" y="{y_top+1}" width="{w-2}" height="{h-2}" fill="url(#warmLightGrad)"/>',
        f'<rect x="{x+2}" y="{y_top+2}" width="{w-4}" height="{h-4}" fill="none" stroke="#F7F5F0" stroke-width="2.5"/>',
    ]
    if style == "louvered":
        for ly in range(int(y_top + 8), int(y_top + h - 6), 6):
            parts.append(f'<line x1="{x+4}" y1="{ly}" x2="{x+w-4}" y2="{ly}" stroke="#E5E0D6" stroke-width="2"/>')
    elif style == "multipane":
        for frac in (0.33, 0.67):
            parts.append(f'<line x1="{x+w*frac}" y1="{y_top+2}" x2="{x+w*frac}" y2="{y_top+h-2}" stroke="#F7F5F0" stroke-width="1.5"/>')
        for frac in (0.20, 0.40, 0.60, 0.80):
            parts.append(f'<line x1="{x+2}" y1="{y_top+h*frac}" x2="{x+w-2}" y2="{y_top+h*frac}" stroke="#F7F5F0" stroke-width="1.5"/>')
    elif style == "blind":
        parts.append(f'<rect x="{x+4}" y="{y_top+4}" width="{w-8}" height="{h-8}" fill="#E6E1D7" opacity="0.82"/>')
        parts.append(f'<line x1="{x+2}" y1="{y_top+h*0.5}" x2="{x+w-2}" y2="{y_top+h*0.5}" stroke="#F7F5F0" stroke-width="2.5"/>')
    else:
        parts.append(f'<line x1="{x+2}" y1="{y_top+h*0.5}" x2="{x+w-2}" y2="{y_top+h*0.5}" stroke="#F7F5F0" stroke-width="2.5"/>')
        parts.append(f'<line x1="{x+2}" y1="{y_top+h*0.5}" x2="{x+w-2}" y2="{y_top+h*0.5}" stroke="{INK}" stroke-width="0.9"/>')
        parts.append(f'<rect x="{x+4}" y="{y_top+4}" width="{w-8}" height="{h*0.35}" fill="{WINDOW_CURTAIN}" opacity="0.22"/>')

    parts.append(f'<rect x="{x-5}" y="{y_top+h+1}" width="{w+10}" height="6" fill="#E6E1D8" stroke="{INK}" stroke-width="1.1"/>')
    return "\n    ".join(parts)


def draw_front_railing(x0, x1, y_plinth=598):
    rw = x1 - x0
    rh = 46
    y_top = y_plinth - rh
    parts = [
        # Basement window behind railing
        f'<rect x="{(x0+x1)/2 - 26}" y="{y_plinth-22}" width="52" height="22" fill="#23292E" stroke="{INK}" stroke-width="1"/>',
        # Plinth wall
        f'<rect x="{x0}" y="{y_plinth}" width="{rw}" height="24" fill="{PLINTH_STONE}" stroke="{INK}" stroke-width="1.2"/>',
        f'<rect x="{x0}" y="{y_plinth}" width="{rw}" height="5" fill="{PLINTH_DARK}" opacity="0.45"/>',
        # Top & bottom horizontal bars
        f'<line x1="{x0}" y1="{y_top+8}" x2="{x1}" y2="{y_top+8}" stroke="{IRON}" stroke-width="2"/>',
        f'<line x1="{x0}" y1="{y_plinth-4}" x2="{x1}" y2="{y_plinth-4}" stroke="{IRON}" stroke-width="2"/>',
    ]
    step = 11
    rx = x0 + 5
    while rx < x1 - 3:
        parts.append(f'<line x1="{rx}" y1="{y_top+4}" x2="{rx}" y2="{y_plinth}" stroke="{IRON}" stroke-width="1.5"/>')
        parts.append(f'<polygon points="{rx},{y_top} {rx-2.2},{y_top+5} {rx+2.2},{y_top+5}" fill="{GOLD_MEDALLION}" stroke="{IRON}" stroke-width="0.5"/>')
        rx += step
    return "\n    ".join(parts)


def draw_lamppost(cx, y_base=628, height=225):
    y_top = y_base - height
    return f"""    <g class="lamppost">
      <circle class="lamp-glow" cx="{cx}" cy="{y_top+21}" r="42" fill="url(#lampGlowGrad)"/>
      <rect x="{cx-6}" y="{y_base-26}" width="12" height="26" fill="{IRON}"/>
      <rect x="{cx-3}" y="{y_top+32}" width="6" height="{height-58}" fill="{IRON}"/>
      <line x1="{cx-14}" y1="{y_top+48}" x2="{cx+14}" y2="{y_top+48}" stroke="{IRON}" stroke-width="2.5"/>
      <polygon class="lamp-lantern" points="{cx-10},{y_top+32} {cx+10},{y_top+32} {cx+14},{y_top+10} {cx-14},{y_top+10}" fill="#DDE6EC" fill-opacity="0.7" stroke="{IRON}" stroke-width="1.8"/>
      <polygon points="{cx-16},{y_top+10} {cx+16},{y_top+10} {cx},{y_top}" fill="{IRON}"/>
    </g>"""


def draw_street_sign(cx, y_base=628, tall=False):
    h = 185 if tall else 160
    y_top = y_base - h
    plate = (
        f'<rect x="{cx-10}" y="{y_top}" width="20" height="34" rx="2" fill="#F2F0EB" stroke="{INK}" stroke-width="1.2"/>'
        f'<rect x="{cx-7}" y="{y_top+4}" width="14" height="8" fill="#1D4B8F"/>'
        if tall
        else f'<rect x="{cx-5}" y="{y_top}" width="10" height="14" fill="#E3B938" stroke="{INK}" stroke-width="1"/>'
    )
    return f"""    <g class="street-sign">
      <line x1="{cx}" y1="{y_top+14}" x2="{cx}" y2="{y_base}" stroke="{IRON}" stroke-width="2.6"/>
      {plate}
    </g>"""


def draw_plaque(x, y):
    return f"""    <g class="plaque">
      <rect x="{x}" y="{y}" width="36" height="16" rx="2" fill="#F4F1EA" stroke="{INK}" stroke-width="1.2"/>
      <text x="{x+18}" y="{y+7.5}" text-anchor="middle" font-family="Georgia, serif" font-size="4.8" font-weight="bold" fill="{INK}">VICTORIA</text>
      <text x="{x+18}" y="{y+13}" text-anchor="middle" font-family="Georgia, serif" font-size="4.8" font-weight="bold" fill="{INK}">PLACE</text>
    </g>"""


def build_terrace_svg(side_name, houses, extras):
    x_start = MARGIN_X
    x_end = MARGIN_X + HOUSE_W * NUM_HOUSES
    terrace_w = HOUSE_W * NUM_HOUSES

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {TOTAL_W} {TOTAL_H}" width="{TOTAL_W}" height="{TOTAL_H}" id="terrace-{side_name}">',
        svg_defs(),
        # Sky background (day + dusk crossfade)
        f'  <rect x="0" y="0" width="{TOTAL_W}" height="{TOTAL_H}" fill="url(#skyGrad)"/>',
        f'  <rect class="dusk-sky" x="0" y="0" width="{TOTAL_W}" height="{TOTAL_H}" fill="url(#duskSkyGrad)"/>',
        # Main terrace body
        f'  <rect x="{x_start}" y="72" width="{terrace_w}" height="328" fill="url(#upperWallGrad)" stroke="{INK}" stroke-width="1.5"/>',
        f'  <rect x="{x_start}" y="400" width="{terrace_w}" height="222" fill="url(#groundWallGrad)" stroke="{INK}" stroke-width="1.5"/>',
        # Continuous cornice & parapet at top
        f'  <rect x="{x_start-6}" y="54" width="{terrace_w+12}" height="10" fill="#E3DED4" stroke="{INK}" stroke-width="1.4" filter="url(#softShadow)"/>',
        f'  <rect x="{x_start-3}" y="64" width="{terrace_w+6}" height="8" fill="#EFECE4" stroke="{INK}" stroke-width="1.2"/>',
        # Rusticated horizontal ashlar courses on ground floor
    ]
    for ry in range(418, 618, 22):
        lines.append(f'  <line x1="{x_start}" y1="{ry}" x2="{x_end}" y2="{ry}" stroke="{STUCCO_GROUND_LINE}" stroke-width="1.1"/>')

    # Subtle party-wall vertical dividers
    for i in range(1, NUM_HOUSES):
        px = x_start + i * HOUSE_W
        lines.append(f'  <line x1="{px}" y1="72" x2="{px}" y2="622" stroke="{INK_SOFT}" stroke-width="0.6" stroke-dasharray="4,4" opacity="0.35"/>')

    # Pavement & road
    lines.extend([
        f'  <rect x="0" y="622" width="{TOTAL_W}" height="18" fill="{PAVEMENT}" stroke="{INK}" stroke-width="1.2"/>',
        f'  <rect x="0" y="640" width="{TOTAL_W}" height="60" fill="url(#roadGrad)"/>',
        f'  <line x1="0" y1="646" x2="{TOTAL_W}" y2="646" stroke="{YELLOW_LINE}" stroke-width="2"/>',
        f'  <line x1="0" y1="651" x2="{TOTAL_W}" y2="651" stroke="{YELLOW_LINE}" stroke-width="2"/>',
    ])

    # Render each house as an interactive <g>
    for idx, h in enumerate(houses):
        hx = x_start + idx * HOUSE_W
        left_cx = hx + HOUSE_W * 0.28
        right_cx = hx + HOUSE_W * 0.72
        door_side = h["door_side"]  # "left" or "right"
        door_cx = left_cx if door_side == "left" else right_cx
        win_cx = right_cx if door_side == "left" else left_cx

        # Balcony spans over both first-floor windows of this house
        bal_x0 = hx + 22
        bal_x1 = hx + HOUSE_W - 22

        # Railing covers the non-door half
        if door_side == "left":
            rail_x0, rail_x1 = hx + HOUSE_W * 0.47, hx + HOUSE_W - 8
        else:
            rail_x0, rail_x1 = hx + 8, hx + HOUSE_W * 0.53

        lines.append(f'  <g id="house-{h["num"]}" class="house-group" data-house="{h["num"]}">')
        # Invisible hover hit-target covering the house bay
        lines.append(f'    <rect class="house-hit" x="{hx}" y="54" width="{HOUSE_W}" height="568" fill="transparent"/>')
        lines.append("    " + draw_sash_window_top(left_cx, 110, open_sash=h.get("open_top_left", False)))
        lines.append("    " + draw_sash_window_top(right_cx, 110))
        lines.append("    " + draw_first_floor_window(left_cx, 250))
        lines.append("    " + draw_first_floor_window(right_cx, 250))
        lines.append("    " + draw_balcony(bal_x0, bal_x1, y_deck=386))
        lines.append("    " + draw_ground_window(win_cx, 444, style=h.get("ground_win", "standard")))
        lines.append("    " + draw_front_railing(rail_x0, rail_x1, y_plinth=598))
        lines.append("    " + draw_portico_and_door(door_cx, y_top=414, has_wreath=h.get("wreath", False)))
        lines.append("  </g>")

    # Street furniture (lampposts, plaques, parking signs)
    for item in extras:
        kind = item[0]
        if kind == "lamppost":
            lines.append(draw_lamppost(item[1]))
        elif kind == "sign":
            lines.append(draw_street_sign(item[1], tall=item[2]))
        elif kind == "plaque":
            lines.append(draw_plaque(item[1], item[2]))

    # Subtle dusk ambient shade over walls/road (windows & lamps sit above or glow through)
    lines.append(f'  <rect class="dusk-shade" x="0" y="0" width="{TOTAL_W}" height="{TOTAL_H}" fill="#141C2E" pointer-events="none"/>')
    # Subtle paper texture overlay
    lines.append(f'  <rect x="0" y="0" width="{TOTAL_W}" height="{TOTAL_H}" fill="#FFF" filter="url(#paperGrain)" pointer-events="none"/>')
    lines.append("</svg>")
    return "\n".join(lines)


NORTH_HOUSES = [
    {"num": 6, "door_side": "left", "ground_win": "standard"},
    {"num": 5, "door_side": "left", "ground_win": "louvered"},
    {"num": 4, "door_side": "left", "ground_win": "standard", "wreath": True},
    {"num": 3, "door_side": "left", "ground_win": "standard"},
    {"num": 2, "door_side": "left", "ground_win": "multipane"},
    {"num": 1, "door_side": "left", "ground_win": "standard", "open_top_left": True},
]

NORTH_EXTRAS = [
    ("lamppost", MARGIN_X - 24),
    ("sign", MARGIN_X + HOUSE_W + 22, False),
    ("sign", MARGIN_X + HOUSE_W * 3 + 340, False),
    ("plaque", MARGIN_X + HOUSE_W * 6 - 50, 418),
    ("lamppost", MARGIN_X + HOUSE_W * 6 + 22),
]

SOUTH_HOUSES = [
    {"num": 12, "door_side": "right", "ground_win": "louvered"},
    {"num": 11, "door_side": "right", "ground_win": "standard"},
    {"num": 10, "door_side": "right", "ground_win": "blind"},
    {"num": 9, "door_side": "right", "ground_win": "standard"},
    {"num": 8, "door_side": "right", "ground_win": "standard"},
    {"num": 7, "door_side": "right", "ground_win": "standard"},
]

SOUTH_EXTRAS = [
    ("plaque", MARGIN_X + 10, 418),
    ("sign", MARGIN_X + HOUSE_W - 4, True),
    ("lamppost", MARGIN_X + HOUSE_W * 3 + 115),
    ("sign", MARGIN_X + HOUSE_W * 5 + 14, True),
]


def main():
    north_svg = build_terrace_svg("north", NORTH_HOUSES, NORTH_EXTRAS)
    south_svg = build_terrace_svg("south", SOUTH_HOUSES, SOUTH_EXTRAS)

    north_path = os.path.join(OUT_DIR, "victoria_place_north_elevation.svg")
    south_path = os.path.join(OUT_DIR, "victoria_place_south_elevation.svg")
    with open(north_path, "w", encoding="utf-8") as f:
        f.write(north_svg)
    with open(south_path, "w", encoding="utf-8") as f:
        f.write(south_svg)
    print(f"Wrote {north_path} ({os.path.getsize(north_path):,} bytes)")
    print(f"Wrote {south_path} ({os.path.getsize(south_path):,} bytes)")


if __name__ == "__main__":
    main()
