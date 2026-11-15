"""Regenerate the car / road-edge / centre-dash sprites in race.p8.

Writes sprites 64-95 (gfx rows 32-47) and leaves the rest of the cart untouched.
Run from the repo root:  python tools/gen_sprites.py
"""
import math
import os

S = 5  # supersampling for the car body
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CART = os.path.join(ROOT, 'race.p8')


def car_pixel(cu, cv):
    L = 3.1
    W = 1.95
    r = 0.8
    ax = max(abs(cu) - (W - r), 0)
    ay = max(abs(cv) - (L - r), 0)
    if math.hypot(ax, ay) > r:
        return None
    if -2.7 < cv < -1.1 and abs(cu) < 1.35:
        return 7  # windscreen
    if 1.6 < cv < 2.4 and abs(cu) < 1.1:
        return 6  # rear window
    return 8


def car_sprite(k):
    ang = k * math.pi / 4
    rows = []
    for y in range(8):
        row = ''
        for x in range(8):
            counts = {}
            n = 0
            for sy in range(S):
                for sx in range(S):
                    u = x + (sx + .5) / S - 3.5
                    v = y + (sy + .5) / S - 3.5
                    c = math.cos(ang)
                    s = math.sin(ang)
                    cu = u * c + v * s
                    cv = -u * s + v * c
                    val = car_pixel(cu, cv)
                    if val is not None:
                        counts[val] = counts.get(val, 0) + 1
                        n += 1
            row += '0' if n < S * S * 0.4 else '%x' % max(counts, key=counts.get)
        rows.append(row)
    return rows


def line_sprite(k, half_len, thick, col=7):
    # k: 0 = up, clockwise, in 1/8 turns (PICO-8 turns)
    a = k / 8.0 * 2 * math.pi
    dx = math.sin(a)
    dy = -math.cos(a)
    rows = []
    for y in range(8):
        row = ''
        for x in range(8):
            u = x + .5 - 4
            v = y + .5 - 4
            along = u * dx + v * dy
            across = abs(u * dy - v * dx)
            row += '%x' % col if abs(along) <= half_len and across <= thick else '0'
        rows.append(row)
    return rows


def sprite_rows():
    cars = [car_sprite(k) for k in range(8)]
    edges = [line_sprite(k, 5.6, 0.8) for k in range(8)]
    dashes = [line_sprite(k, 2.3, 0.55) for k in range(8)]
    rows = []
    for y in range(8):
        rows.append(''.join(cars[k][y] for k in range(8)) +
                    ''.join(edges[k][y] for k in range(8)))
    for y in range(8):
        rows.append(''.join(dashes[k][y] for k in range(8)) + '0' * 64)
    for r in rows:
        assert len(r) == 128
    return rows


def main():
    with open(CART, encoding='utf-8') as f:
        lines = f.read().split('\n')

    start = lines.index('__gfx__') + 1
    end = start
    while end < len(lines) and not lines[end].startswith('__'):
        end += 1
    gfx = lines[start:end]
    while len(gfx) < 48:
        gfx.append('0' * 128)
    gfx[32:48] = sprite_rows()
    lines[start:end] = gfx

    with open(CART, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(lines))
    print('rewrote sprites 64-95 in', CART)


if __name__ == '__main__':
    main()
