#!/usr/bin/env python3
"""Generate preview images (PPM) for the Rinkhals Custom backgrounds.

Everything is drawn programmatically from the palettes in
ui/backgrounds.py - no third-party artwork. Usage:
    python3 generate_backgrounds.py [output_dir]
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), '..', 'ui'))
from backgrounds import BACKGROUNDS  # noqa: E402

WIDTH, HEIGHT = 272, 480


def pixel(theme, x, y):
    bg, to = theme['background'], theme['background_to']
    t = y / max(HEIGHT - 1, 1)
    r, g, b = (int(bg[i] + (to[i] - bg[i]) * t) for i in range(3))
    pattern = theme.get('pattern')
    accent = theme['primary']
    if pattern == 'grid' and (x % 34 == 0 or y % 34 == 0):
        r, g, b = (min(255, r + 40), min(255, g + 70), min(255, b + 90))
    elif pattern == 'dots' and (x % 36 - 18) ** 2 + (y % 36 - 18) ** 2 < 9:
        r, g, b = accent
    elif pattern == 'stripes' and (x + y) % 48 < 4:
        r, g, b = accent
    elif pattern == 'checker' and ((x // 34) + (y // 34)) % 2:
        r, g, b = (min(255, r + 18), min(255, g + 18), min(255, b + 10))
    return r, g, b


def write_ppm(path, theme):
    with open(path, 'wb') as f:
        f.write(b'P6\n%d %d\n255\n' % (WIDTH, HEIGHT))
        for y in range(HEIGHT):
            f.write(bytes(v for x in range(WIDTH) for v in pixel(theme, x, y)))


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(out, exist_ok=True)
    for name, theme in BACKGROUNDS.items():
        path = os.path.join(out, name + '.ppm')
        write_ppm(path, theme)
        print(path)


if __name__ == '__main__':
    main()
