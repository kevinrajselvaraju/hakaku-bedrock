"""Draws the README maps as SVG: one bordered card per area, one square per item.

Cards are packed into rows so every label stays readable, however few items an area has.
Standard library only.
"""
import html

COLOURS = {"pass": "#2EAD6B", "fail": "#E5484D", "skip": "#6B7A8C", "live": "#2EAD6B", "fakes": "#E8C44A", "todo": "#E5484D",
           "verified": "#2EAD6B", "partial": "#E8C44A"}
CELL = 19      # pitch of one square
SQ = 16        # size of one square
HEADER = 26
PAD = 8
MAXCOLS = 10


def esc(s):
    return html.escape(str(s), quote=True)


def card_size(label, n):
    cols = max(1, min(n, MAXCOLS))
    rows = -(-n // cols)
    w = max(cols * CELL + 2 * PAD, int(len(label) * 7.3) + 2 * PAD + 34)
    return w, HEADER + rows * CELL + PAD, cols


def card_svg(label, cells, x, y, w, h, cols):
    parts = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="#0f2742" stroke="#2c5282"/>',
             f'<text x="{x + PAD}" y="{y + 17}" class="a">{esc(label)} <tspan class="n">{len(cells)}</tspan></text>']
    for k, (status, title) in enumerate(cells):
        cx, cy = x + PAD + (k % cols) * CELL, y + HEADER + (k // cols) * CELL
        parts.append(f'<rect x="{cx}" y="{cy}" width="{SQ}" height="{SQ}" rx="3" fill="{COLOURS[status]}"><title>{esc(title)}</title></rect>')
    return "\n".join(parts)


def draw_areas(areas, width, top=92):
    """areas: [(label, [(status, hover title)])] -> (svg body, total height). Biggest areas first."""
    areas = sorted(areas, key=lambda a: -len(a[1]))
    x, y, row_h, out = 12, top, 0, []
    for label, cells in areas:
        w, h, cols = card_size(label, len(cells))
        if x + w > width - 12 and x > 12:
            x, y, row_h = 12, y + row_h + 8, 0
        out.append(card_svg(label, cells, x, y, w, h, cols))
        x, row_h = x + w + 8, max(row_h, h)
    return "\n".join(out), y + row_h + 16


def svg_page(title, subtitle, legend, body, width, height):
    leg, lx = [], 20
    for colour, text in legend:
        leg.append(f'<rect x="{lx}" y="64" width="12" height="12" rx="3" fill="{colour}"/><text x="{lx + 18}" y="74" class="l">{esc(text)}</text>')
        lx += 34 + int(7 * len(text))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" role="img" aria-label="{esc(title)}">'
            '<style>text{font-family:Segoe UI,Arial,sans-serif}.t{font-size:20px;font-weight:700;fill:#fff}'
            '.s{font-size:12px;fill:#9fb3c8}.l{font-size:12px;fill:#dbe7f3}.a{font-size:12px;font-weight:700;fill:#E8C44A}'
            '.n{fill:#9fb3c8;font-weight:400}</style>'
            f'<rect width="{width}" height="{height}" rx="12" fill="#0B1D33"/>'
            f'<text x="20" y="32" class="t">{esc(title)}</text><text x="20" y="50" class="s">{esc(subtitle)}</text>'
            + "".join(leg) + body + "</svg>\n")
