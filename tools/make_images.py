"""Draw the HAK AKU mark and write every brand image into frontend/assets/.

Needs Pillow (pip install pillow). Used by hand only; the app does not depend on it.
Run: python tools/make_images.py frontend/assets/fonts/ubuntu-latin-700-normal.woff2
(without a font argument it falls back to Segoe UI Bold on Windows).
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

NAVY, GOLD, WHITE, BLACK = '#0B1D33', '#E8C44A', '#FFFFFF', '#000000'
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'frontend', 'assets')

# One geometry on a 64x64 grid, used for both the SVG and the PNG files.
HEXAGON = [(32, 2), (58, 17), (58, 47), (32, 62), (6, 47), (6, 17)]
BORDER = 3
SHAPES = [  # (colour, points); None = white on dark backgrounds, black on light ones
    (None, [(32.3, 25.7), (45.8, 39.2), (42.2, 42.8), (28.7, 29.3)]),   # handle
    (GOLD, [(31.3, 12.7), (38.3, 19.7), (22.7, 35.3), (15.7, 28.3)]),    # gavel head
    (None, [(19, 42), (37, 42), (37, 46), (19, 46)]),                   # base, top
    (None, [(16, 46), (40, 46), (40, 50), (16, 50)]),                    # base, bottom
]


def points(pts):
    return ' '.join('%g,%g' % p for p in pts)


def svg(part, dark_part=None):
    """The logo with no background. dark_part recolours handle and base for dark browser tabs."""
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">']
    if dark_part:
        out.append('  <style>.part{fill:%s}@media(prefers-color-scheme:dark){.part{fill:%s}}</style>' % (part, dark_part))
    out.append('  <polygon points="%s" fill="none" stroke="%s" stroke-width="%d" stroke-linejoin="round"/>'
               % (points(HEXAGON), GOLD, BORDER))
    for colour, pts in SHAPES:
        if colour:
            paint = 'fill="%s"' % colour
        else:
            paint = 'class="part"' if dark_part else 'fill="%s"' % part
        out.append('  <polygon points="%s" %s/>' % (points(pts), paint))
    return '\n'.join(out + ['</svg>']) + '\n'


def mark(size, part, background=None, scale=1.0):
    """The logo as a square image, drawn 4x larger and shrunk for smooth edges."""
    big = size * 4
    img = Image.new('RGBA', (big, big), background or (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    k = big / 64 * scale
    off = (big - 64 * k) / 2

    def at(pts):
        return [(x * k + off, y * k + off) for x, y in pts]

    hexagon = at(HEXAGON)
    d.line(hexagon + hexagon[:2], fill=GOLD, width=max(1, round(BORDER * k)), joint='curve')
    for colour, pts in SHAPES:
        d.polygon(at(pts), fill=colour or part)
    return img.resize((size, size), Image.LANCZOS)


def share_card(font_path):
    img = Image.new('RGB', (1200, 630), NAVY)
    d = ImageDraw.Draw(img)
    logo = mark(190, WHITE)
    img.paste(logo, (505, 50), logo)
    for text, y, size, colour in [('HAK AKU', 285, 52, GOLD),
                                  ('Know your rights.', 400, 76, WHITE),
                                  ('Act before the deadline.', 500, 76, WHITE)]:
        d.text((600, y), text, font=ImageFont.truetype(font_path, size), fill=colour, anchor='mm')
    d.rectangle([0, 618, 1200, 630], fill=GOLD)
    return img


def main():
    font = sys.argv[1] if len(sys.argv) > 1 else 'C:/Windows/Fonts/segoeuib.ttf'
    # logo.svg sits on the navy header; the favicon follows the browser's light or dark tabs.
    for name, text in (('logo.svg', svg(WHITE)), ('favicon.svg', svg(BLACK, WHITE))):
        with open(os.path.join(ASSETS, name), 'w', encoding='utf-8', newline='\n') as f:
            f.write(text)
    mark(32, BLACK).save(os.path.join(ASSETS, 'favicon-32.png'))
    for name, size in (('icon-192.png', 192), ('icon-512.png', 512)):
        mark(size, BLACK, scale=0.86).save(os.path.join(ASSETS, name))
    # iPhone fills see-through areas with black, so its icon keeps a white square.
    mark(180, BLACK, WHITE, 0.86).convert('RGB').save(os.path.join(ASSETS, 'apple-touch-icon.png'))
    share_card(font).save(os.path.join(ASSETS, 'og-image.png'), optimize=True)


if __name__ == '__main__':
    main()
