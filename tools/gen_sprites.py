"""Regenerate the road-edge / centre-dash sprites in race.p8.

Touches sprites 72-87 only (the right half of gfx rows 32-39 and the left half of
rows 40-47) and leaves everything else alone. The cars (64-71, 96-103) are
hand-drawn in PICO-8 and must NOT be generated — an earlier version of this
script overwrote them, so the range is deliberately narrow now.

Run from the repo root:  python tools/gen_sprites.py
"""
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CART = os.path.join(ROOT, 'race.p8')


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

    edges = [line_sprite(k, 5.6, 0.8) for k in range(8)]
    dashes = [line_sprite(k, 2.3, 0.55) for k in range(8)]
    # sprites 72-79: gfx rows 32-39, right half (64-71 hold the hand-drawn cars)
    for y in range(8):
        gfx[32 + y] = gfx[32 + y][:64] + ''.join(edges[k][y] for k in range(8))
    # sprites 80-87: gfx rows 40-47, left half
    for y in range(8):
        gfx[40 + y] = ''.join(dashes[k][y] for k in range(8)) + gfx[40 + y][64:]

    lines[start:end] = gfx

    with open(CART, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(lines))
    print('rewrote sprites 72-95 in', CART)


if __name__ == '__main__':
    main()
