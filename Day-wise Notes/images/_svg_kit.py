"""Small drawing kit that produces colourful, consistent SVG diagrams for the course notes."""
import math
from xml.sax.saxutils import escape

W = 900
FONT = "Segoe UI, Roboto, Helvetica, Arial, sans-serif"
INK = "#1F2937"
MUTED = "#4B5563"
ARROW = "#64748B"

# (fill, stroke) pairs: friendly, distinct colours
PALETTE = {
    "blue": ("#E0ECFF", "#2F6FE4"),
    "green": ("#DCF5E7", "#1E9E5A"),
    "orange": ("#FFF1D6", "#E08A00"),
    "purple": ("#EEE7FF", "#7C4DDB"),
    "pink": ("#FDE4F1", "#D63F8C"),
    "teal": ("#D5F5F1", "#0F9C8C"),
    "red": ("#FFE1E1", "#DC3B3B"),
    "yellow": ("#FFF8C5", "#B59400"),
    "grey": ("#EEF1F5", "#6B7280"),
}
CYCLE = ["blue", "green", "orange", "purple", "pink", "teal", "red", "yellow"]


def col(i):
    return CYCLE[i % len(CYCLE)]


def wrap(text, max_chars):
    words, lines, line = str(text).split(), [], ""
    for w in words:
        if len(line) + len(w) + (1 if line else 0) <= max_chars:
            line = f"{line} {w}" if line else w
        else:
            if line:
                lines.append(line)
            line = w
    if line:
        lines.append(line)
    return lines or [""]


def chars_for(width, fs):
    return max(6, int((width - 20) / (fs * 0.55)))


class Svg:
    def __init__(self, title, subtitle=""):
        self.parts = []
        self.title, self.subtitle = title, subtitle
        self.top = 70 if subtitle else 52

    def add(self, s):
        self.parts.append(s)

    def text(self, x, y, s, size=14, weight="normal", fill=INK, anchor="middle"):
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" '
                 f'fill="{fill}" text-anchor="{anchor}">{escape(str(s))}</text>')

    def lines(self, x, y, lines, size=14, weight="normal", fill=INK, anchor="middle", lh=None):
        lh = lh or size * 1.3
        for i, ln in enumerate(lines):
            self.text(x, y + i * lh, ln, size, weight, fill, anchor)
        return len(lines) * lh

    def rect(self, x, y, w, h, color, rx=14, dash=False, sw=2):
        fill, stroke = PALETTE[color]
        d = ' stroke-dasharray="6 5"' if dash else ""
        self.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" '
                 f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def head(self, x, y, ux, uy, color=ARROW):
        """Solid arrowhead with its tip at (x, y), pointing along (ux, uy)."""
        L = math.hypot(ux, uy) or 1
        ux, uy = ux / L, uy / L
        bx, by = x - ux * 11, y - uy * 11
        px, py = -uy * 6, ux * 6
        self.add(f'<polygon points="{x:.1f},{y:.1f} {bx + px:.1f},{by + py:.1f} {bx - px:.1f},{by - py:.1f}" fill="{color}"/>')

    def arrow(self, x1, y1, x2, y2, color=ARROW, dash=False, label=None):
        d = ' stroke-dasharray="6 5"' if dash else ""
        L = math.hypot(x2 - x1, y2 - y1) or 1
        ex, ey = x2 - (x2 - x1) / L * 9, y2 - (y2 - y1) / L * 9
        self.add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{color}" '
                 f'stroke-width="2.5"{d}/>')
        self.head(x2, y2, x2 - x1, y2 - y1, color)
        if label:
            self.text((x1 + x2) / 2, (y1 + y2) / 2 - 8, label, 12, fill=MUTED)

    def elbow_down(self, x1, y1, midy, x2, y2, color=ARROW):
        """Down from (x1,y1) to midy, across to x2, down to (x2,y2), with an arrowhead."""
        self.add(f'<path d="M{x1:.1f} {y1:.1f} V{midy:.1f} H{x2:.1f} V{y2 - 9:.1f}" fill="none" '
                 f'stroke="{color}" stroke-width="2.5"/>')
        self.head(x2, y2, 0, 1, color)

    def box(self, x, y, w, color, title, sub="", icon="", fs=15, min_h=0, measure=False):
        """Rounded box with optional icon, bold title and wrapped sub text. Returns height."""
        t_lines = wrap(title, chars_for(w, fs))
        s_lines = wrap(sub, chars_for(w, 12.5)) if sub else []
        h = 16 + (32 if icon else 0) + len(t_lines) * fs * 1.25 + (len(s_lines) * 16 + 6 if s_lines else 0) + 12
        h = max(h, min_h)
        if measure:
            return h
        self.rect(x, y, w, h, color)
        cy = y + 16
        if icon:
            self.text(x + w / 2, cy + 22, icon, 24)
            cy += 32
        cy += fs
        self.lines(x + w / 2, cy, t_lines, fs, "bold", INK, lh=fs * 1.25)
        cy += len(t_lines) * fs * 1.25
        if s_lines:
            self.lines(x + w / 2, cy + 4, s_lines, 12.5, fill=MUTED, lh=16)
        return h

    def render(self, height):
        head = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{height:.0f}" '
            f'viewBox="0 0 {W} {height:.0f}" font-family="{FONT}">',
            f'<rect x="1" y="1" width="{W - 2}" height="{height - 2:.0f}" rx="18" fill="#FFFFFF" stroke="#E5E7EB" stroke-width="2"/>',
            f'<text x="{W / 2}" y="36" font-size="22" font-weight="bold" fill="{INK}" text-anchor="middle">{escape(self.title)}</text>',
        ]
        if self.subtitle:
            head.append(f'<text x="{W / 2}" y="60" font-size="14" fill="{MUTED}" text-anchor="middle">{escape(self.subtitle)}</text>')
        return "\n".join(head + self.parts + ["</svg>"])


# ---------- diagram types ----------

def flow(title, steps, subtitle="", vertical=None, note=None):
    """steps: list of (icon, title, sub). Horizontal when 5 or fewer, else vertical."""
    s = Svg(title, subtitle)
    n = len(steps)
    vertical = n > 5 if vertical is None else vertical
    y0 = s.top + 14
    if not vertical:
        gap = 34
        bw = (W - 48 - gap * (n - 1)) / n
        h = max(s.box(0, 0, bw, "blue", st[1], st[2], st[0], measure=True) for st in steps)
        for i, st in enumerate(steps):
            ic, t, sub = st[:3]
            x = 24 + i * (bw + gap)
            s.box(x, y0, bw, st[3] if len(st) > 3 else col(i), t, sub, ic, min_h=h)
            if i < n - 1:
                s.arrow(x + bw + 3, y0 + h / 2, x + bw + gap - 3, y0 + h / 2)
        end = y0 + h
    else:
        bw, x = 600, (W - 600) / 2
        y = y0
        for i, st in enumerate(steps):
            ic, t, sub = st[:3]
            label = f"{i + 1}. {t}"
            h = s.box(x, y, bw, st[3] if len(st) > 3 else col(i), label, sub, "", fs=15)
            if ic:
                s.text(x + 32, y + h / 2 + 9, ic, 24)
            if i < n - 1:
                s.arrow(W / 2, y + h + 2, W / 2, y + h + 26)
            y += h + 28
        end = y - 28
    if note:
        end += 34
        s.text(W / 2, end, note, 14, fill=MUTED)
    return s.render(end + 26)


def cycle(title, steps, subtitle="", center=""):
    """Nodes on an ellipse, arrows go around clockwise."""
    s = Svg(title, subtitle)
    n = len(steps)
    cx, cy = W / 2, s.top + 230
    rx, ry = 300, 170
    bw, bh = 176, 0
    bh = max(s.box(0, 0, bw, "blue", t, sub, ic, fs=14, measure=True) for ic, t, sub in steps)
    pts = []
    for i in range(n):
        a = -math.pi / 2 + 2 * math.pi * i / n
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    if center:
        s.lines(cx, cy - 6, wrap(center, 22), 16, "bold", MUTED)
    for i in range(n):
        (x1, y1), (x2, y2) = pts[i], pts[(i + 1) % n]
        dx, dy = x2 - x1, y2 - y1
        L = math.hypot(dx, dy)
        ux, uy = dx / L, dy / L
        hw, hh = bw / 2 + 6, bh / 2 + 6
        t = min(hw / abs(ux) if ux else 1e9, hh / abs(uy) if uy else 1e9)
        s.arrow(x1 + ux * t, y1 + uy * t, x2 - ux * t, y2 - uy * t)
    for i, ((x, y), (ic, t, sub)) in enumerate(zip(pts, steps)):
        s.box(x - bw / 2, y - bh / 2, bw, col(i), t, sub, ic, fs=14, min_h=bh)
    return s.render(cy + ry + bh / 2 + 30)


def pyramid(title, levels, subtitle=""):
    """levels: top to bottom, (label, note, color)."""
    s = Svg(title, subtitle)
    n = len(levels)
    top_y, lh = s.top + 16, 78
    apex_x, base_w = 300, 460
    for i, (label, note, color) in enumerate(levels):
        y1, y2 = top_y + i * lh, top_y + (i + 1) * lh
        w1, w2 = base_w * (i / n), base_w * ((i + 1) / n)
        if i == 0:
            w1 = 0
        fill, stroke = PALETTE[color]
        pts = f"{apex_x - w1 / 2},{y1} {apex_x + w1 / 2},{y1} {apex_x + w2 / 2},{y2} {apex_x - w2 / 2},{y2}"
        s.add(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="2.5"/>')
        s.text(apex_x, (y1 + y2) / 2 + (14 if i == 0 else 6), label, 15 if i else 13, "bold")
        s.lines(560, (y1 + y2) / 2 - 4, wrap(note, 42), 13.5, fill=MUTED, anchor="start")
        s.add(f'<line x1="{apex_x + w2 / 2 - 10:.0f}" y1="{(y1 + y2) / 2:.0f}" x2="550" y2="{(y1 + y2) / 2:.0f}" '
              f'stroke="{stroke}" stroke-width="1.5" stroke-dasharray="4 4"/>')
    return s.render(top_y + n * lh + 30)


def compare(title, left, right, subtitle="", vs="VS"):
    """left/right: (heading, items, color, icon)."""
    s = Svg(title, subtitle)
    y0 = s.top + 14
    cw = 380
    heights = []
    for (_, items, _, _) in (left, right):
        h = 64 + sum(len(wrap(it, chars_for(cw - 30, 14))) * 19 + 10 for it in items) + 10
        heights.append(h)
    h = max(heights)
    for k, (head, items, color, icon) in enumerate((left, right)):
        x = 40 if k == 0 else W - 40 - cw
        fill, stroke = PALETTE[color]
        s.rect(x, y0, cw, h, color)
        s.add(f'<rect x="{x}" y="{y0}" width="{cw}" height="50" rx="14" fill="{stroke}"/>')
        s.add(f'<rect x="{x}" y="{y0 + 30}" width="{cw}" height="20" fill="{stroke}"/>')
        s.text(x + cw / 2, y0 + 33, f"{icon}  {head}".strip(), 18, "bold", "#FFFFFF")
        yy = y0 + 76
        for it in items:
            lines = wrap(it, chars_for(cw - 30, 14))
            s.add(f'<circle cx="{x + 20}" cy="{yy - 5}" r="4.5" fill="{stroke}"/>')
            s.lines(x + 34, yy, lines, 14, anchor="start", lh=19)
            yy += len(lines) * 19 + 10
    s.add(f'<circle cx="{W / 2}" cy="{y0 + h / 2}" r="28" fill="{INK}"/>')
    s.text(W / 2, y0 + h / 2 + 6, vs, 15, "bold", "#FFFFFF")
    return s.render(y0 + h + 26)


def cards(title, items, cols=3, subtitle="", fs=15):
    """items: (icon, title, body)."""
    s = Svg(title, subtitle)
    gap = 18
    cw = (W - 48 - gap * (cols - 1)) / cols
    y = s.top + 14
    for r in range(0, len(items), cols):
        row = items[r:r + cols]
        h = max(s.box(0, 0, cw, "blue", it[1], it[2], it[0], fs=fs, measure=True) for it in row)
        offset = (W - 48 - (len(row) * cw + (len(row) - 1) * gap)) / 2
        for j, it in enumerate(row):
            ic, t, b = it[:3]
            s.box(24 + offset + j * (cw + gap), y, cw, it[3] if len(it) > 3 else col(r + j), t, b, ic, fs=fs, min_h=h)
        y += h + gap
    return s.render(y + 8)


def layers(title, items, subtitle=""):
    """Stacked bars top to bottom: (label, sub, icon)."""
    s = Svg(title, subtitle)
    y = s.top + 14
    for i, (label, sub, icon) in enumerate(items):
        lines = wrap(sub, 70)
        h = max(58, 26 + len(lines) * 17 + 14)
        s.rect(60, y, W - 120, h, col(i))
        s.text(96, y + h / 2 + 9, icon, 24)
        s.text(130, y + h / 2 + 6, label, 17, "bold", anchor="start")
        s.lines(360, y + h / 2 - (len(lines) - 1) * 8.5 + 5, lines, 13.5, fill=MUTED, anchor="start", lh=17)
        if i < len(items) - 1:
            s.arrow(W / 2, y + h + 2, W / 2, y + h + 20)
        y += h + 22
    return s.render(y + 4)


def nested(title, levels, subtitle=""):
    """levels: outer to inner (label, sub)."""
    s = Svg(title, subtitle)
    y0, x0, w, h = s.top + 14, 60, W - 120, 90 + 70 * len(levels)
    for i, (label, sub) in enumerate(levels):
        pad = 28 * i
        s.rect(x0 + pad, y0 + pad + 34 * i, w - 2 * pad, h - 2 * pad - 34 * i, col(i), rx=18)
        s.text(x0 + pad + 18, y0 + pad + 34 * i + 28, label, 16, "bold", anchor="start")
        s.text(x0 + w - pad - 18, y0 + pad + 34 * i + 28, sub, 13, fill=MUTED, anchor="end")
    return s.render(y0 + h + 24)


def quadrant(title, x_label, y_label, quads, subtitle=""):
    """quads: [top-left, top-right, bottom-left, bottom-right] each (title, example, color)."""
    s = Svg(title, subtitle)
    x0, y0, qw, qh = 150, s.top + 20, 330, 150
    for i, (t, ex, color) in enumerate(quads):
        x = x0 + (i % 2) * (qw + 12)
        y = y0 + (i // 2) * (qh + 12)
        s.rect(x, y, qw, qh, color)
        s.text(x + qw / 2, y + 40, t, 17, "bold")
        s.lines(x + qw / 2, y + 72, wrap(ex, 40), 13.5, fill=MUTED, lh=18)
    bottom = y0 + 2 * qh + 12
    s.arrow(x0 - 30, bottom, x0 - 30, y0, INK)
    s.add(f'<text x="{x0 - 46}" y="{y0 + qh + 6}" font-size="15" font-weight="bold" fill="{INK}" '
          f'text-anchor="middle" transform="rotate(-90 {x0 - 46} {y0 + qh + 6})">{escape(y_label)}</text>')
    s.arrow(x0, bottom + 26, x0 + 2 * qw + 12, bottom + 26, INK)
    s.text(x0 + qw + 6, bottom + 50, x_label, 15, "bold")
    return s.render(bottom + 70)


def numberline(title, points, zones, subtitle=""):
    """Evenly spaced points on a line (not to scale, so close values stay readable).
    points: (label, valid). zones: (first_index, last_index, label, color)."""
    s = Svg(title, subtitle)
    y = s.top + 120
    n = len(points)
    step = (W - 140) / (n - 1)
    x_of = lambda i: 70 + i * step
    for a, b, label, color in zones:
        fill, stroke = PALETTE[color]
        x1, x2 = x_of(a) - step / 2 + 4, x_of(b) + step / 2 - 4
        s.add(f'<rect x="{x1:.1f}" y="{y - 50}" width="{x2 - x1:.1f}" height="100" rx="10" '
              f'fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>')
        s.text((x1 + x2) / 2, y - 60, label, 14, "bold", stroke)
    s.add(f'<line x1="40" y1="{y}" x2="{W - 40}" y2="{y}" stroke="{INK}" stroke-width="3"/>')
    for i, (label, valid) in enumerate(points):
        c = "#1E9E5A" if valid else "#DC3B3B"
        s.add(f'<circle cx="{x_of(i):.1f}" cy="{y}" r="10" fill="{c}" stroke="#FFFFFF" stroke-width="2"/>')
        s.text(x_of(i), y + 34, label, 16, "bold", c)
    s.add(f'<circle cx="270" cy="{y + 84}" r="8" fill="#1E9E5A"/>')
    s.text(284, y + 89, "valid: should be accepted", 13, fill=MUTED, anchor="start")
    s.add(f'<circle cx="540" cy="{y + 84}" r="8" fill="#DC3B3B"/>')
    s.text(554, y + 89, "invalid: should be rejected", 13, fill=MUTED, anchor="start")
    return s.render(y + 114)


def two_rows(title, row_a, row_b, label_a, label_b, link=None, tags=(), subtitle=""):
    """Two horizontal flows. link=(a_index, b_index, label). tags: (row, index, text, color) pills under boxes."""
    s = Svg(title, subtitle)
    n = max(len(row_a), len(row_b))
    gap, left = 34, 130
    bw = (W - left - 24 - gap * (n - 1)) / n
    ha = max(s.box(0, 0, bw, "blue", t, b, ic, fs=14, measure=True) for ic, t, b in row_a)
    hb = max(s.box(0, 0, bw, "blue", t, b, ic, fs=14, measure=True) for ic, t, b in row_b)
    ya, yb = s.top + 20, s.top + 20 + ha + 110
    xs = [left + i * (bw + gap) for i in range(n)]
    for (row, y, h, lab, base) in ((row_a, ya, ha, label_a, 0), (row_b, yb, hb, label_b, 3)):
        s.lines(66, y + h / 2 - 4, wrap(lab, 12), 13.5, "bold", MUTED)
        for i, (ic, t, b) in enumerate(row):
            s.box(xs[i], y, bw, col(base + i), t, b, ic, fs=14, min_h=h)
            if i < len(row) - 1:
                s.arrow(xs[i] + bw + 3, y + h / 2, xs[i + 1] - 3, y + h / 2)
    if link:
        ia, ib, lab = link
        x1, x2 = xs[ia] + bw / 2, xs[ib] + bw / 2
        midy = ya + ha + 50
        s.elbow_down(x1, ya + ha + 3, midy, x2, yb - 3)
        s.text((x1 + x2) / 2, midy - 8, lab, 13, fill=MUTED)
    bottom = yb + hb
    for row, i, text, color in tags:
        y = (ya + ha if row == 0 else yb + hb) + 12
        fill, stroke = PALETTE[color]
        tw = len(text) * 7.4 + 24
        s.add(f'<rect x="{xs[i] + bw / 2 - tw / 2:.1f}" y="{y}" width="{tw:.1f}" height="28" rx="14" fill="{stroke}"/>')
        s.text(xs[i] + bw / 2, y + 19, text, 13, "bold", "#FFFFFF")
        bottom = max(bottom, y + 28)
    return s.render(bottom + 30)
