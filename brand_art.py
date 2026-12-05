"""Pixel-art brand pieces for IN3CTOR: the IN3CTOR wordmark and the Kuwait Towers skyline banner.
Both are pure SVG built from pixel runs; colours use the same CSS variables as the pixel icons."""
import math, random

V = {'O': ('o', '#20351E'), 'P': ('p', '#A8C66C'), 'L': ('l', '#DCE8B9'), 'W': ('w', '#FFFDF6'),
     'G': ('g', '#52763C'), 'S': ('s', '#C9DB9A'), 'Y': ('sun', '#EFE2A8'), 'B': ('b', '#BFD58C')}


def _paths(grid, order):
    h = len(grid); w = len(grid[0]); out = []
    for key in order:
        d = []
        for y in range(h):
            x = 0
            while x < w:
                if grid[y][x] == key:
                    s = x
                    while x < w and grid[y][x] == key: x += 1
                    d.append(f'M{s} {y}h{x-s}v1h-{x-s}z')
                else:
                    x += 1
        if d:
            v, dflt = V[key]
            out.append(f'<path style="fill:var(--px-{v},{dflt})" d="{"".join(d)}"/>')
    return ''.join(out)


# ---------------------------------------------------------------- wordmark
GLYPHS = {
    'A': [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    'B': ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    'C': [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    'D': ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    'E': ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    'F': ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    'G': [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    'H': ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    'I': ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"],
    'J': ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    'K': ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    'L': ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    'M': ["#...#", "##.##", "#.#.#", "#...#", "#...#", "#...#", "#...#"],
    'N': ["#...#", "##..#", "#.#.#", "#.#.#", "#..##", "#...#", "#...#"],
    'O': [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    'P': ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    'Q': [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    'R': ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    'S': [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    'T': ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    'U': ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    'V': ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    'W': ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    'X': ["#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"],
    'Y': ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    'Z': ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    '0': [".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."],
    '1': ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    '2': [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    '3': ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    '4': ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    '5': ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    '6': [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    '7': ["#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."],
    '8': [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    '9': [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    '-': [".....", ".....", ".....", ".###.", ".....", ".....", "....."],
    '.': [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    ' ': [".....", ".....", ".....", ".....", ".....", ".....", "....."],
}


THIN = set('MW')


def can_wordmark(text):
    return bool(text) and len(text) <= 16 and all(ch in GLYPHS for ch in text.upper())


def wordmark_grid(text):
    text = text.upper(); cols = []
    for i, ch in enumerate(text):
        g = GLYPHS[ch]
        if ch in THIN:   # 1-pixel gaps would fill in when bolded: double only the outer strokes (7 wide)
            bold = [r[0] + r[0] + r[1:4] + r[4] + r[4] for r in g]
        else:
            bold = [''.join('#' if (r[x] == '#' or (x > 0 and r[x-1] == '#')) else '.' for x in range(5)) + ('#' if r[4] == '#' else '.') for r in g]
        w = 3 if ch == ' ' else len(bold[0])
        for x in range(w):
            cols.append([bold[y][x] for y in range(7)])
        if i < len(text) - 1:
            cols += [['.'] * 7]
    W = len(cols) + 1; H = 8
    grid = [['.'] * W for _ in range(H)]
    for x, col in enumerate(cols):
        for y, c in enumerate(col):
            if c == '#':
                grid[y][x] = 'O'
    for y in range(H):
        for x in range(W):
            if grid[y][x] == 'O' and y + 1 < H and x + 1 < W and grid[y+1][x+1] == '.':
                grid[y+1][x+1] = 'S'
    return [''.join(r) for r in grid]


def wordmark(text='IN3CTOR', gap=1):
    grid = wordmark_grid(text); W = len(grid[0]); H = len(grid)
    body = _paths(grid, 'SO')
    return (f'<svg class="wordmark" viewBox="0 0 {W} {H}" width="{W*4}" height="{H*4}" shape-rendering="crispEdges" '
            f'role="img" aria-label="{text}">{body}</svg>')


# ---------------------------------------------------------------- Kuwait Towers banner
def towers(W=320, H=64, seed=7, landmark=True):
    R = random.Random(seed)
    g = [['.'] * W for _ in range(H)]
    def put(x, y, c):
        if 0 <= x < W and 0 <= y < H: g[y][x] = c
    def rect(x0, y0, x1, y1, c):
        for y in range(y0, y1):
            for x in range(x0, x1): put(x, y, c)
    def disc(cx, cy, r, c, ry=None):
        ry = ry or r
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for x in range(int(cx - r) - 1, int(cx + r) + 2):
                if ((x + .5 - cx) / r) ** 2 + ((y + .5 - cy) / ry) ** 2 <= 1: put(x, y, c)
    ground = 52
    # soft background pixels (clouds of light squares)
    for _ in range(26):
        x = R.randrange(0, W); y = R.randrange(2, 30); s = R.choice([2, 2, 3, 4])
        rect(x, y, x + s, y + s, 'L')
    # sun
    disc(212, 22, 9, 'Y')
    # far skyline (light)
    x = 0
    while x < W:
        w = R.randrange(5, 12); h = R.randrange(6, 18)
        if not (landmark and 118 < x < 168):
            rect(x, ground - h, x + w, ground, 'B')
        x += w + R.randrange(0, 3)
    # near skyline (pistachio with windows) on the right
    x = 176
    while x < W - 4:
        w = R.randrange(6, 11); h = R.randrange(10, 26)
        rect(x, ground - h, x + w, ground, 'P')
        for wy in range(ground - h + 2, ground - 2, 3):
            for wx in range(x + 2, x + w - 1, 3): put(wx, wy, 'W')
        put(x, ground - h, 'G'); x += w + R.randrange(1, 4)
    if landmark:  # Kuwait Towers (center ~ x=140)
        # tallest tower: needle + big sphere + small sphere
        rect(141, 4, 143, ground, 'G'); rect(141, 1, 142, 4, 'G')
        disc(142, 28, 7, 'O'); disc(142, 28, 6, 'P')
        for k in range(-5, 6, 2): put(142 + k, 26, 'G'); put(142 + k + 1, 30, 'G')
        rect(136, 28, 149, 29, 'O')
        disc(142, 16, 3.6, 'O'); disc(142, 16, 2.6, 'L')
        # middle tower: needle + one sphere
        rect(128, 14, 130, ground, 'G')
        disc(129, 32, 5.5, 'O'); disc(129, 32, 4.5, 'P')
        for k in range(-3, 4, 2): put(129 + k, 31, 'G')
        # smallest tower: thin needle with tiny cap
        rect(153, 22, 154, ground, 'G'); disc(153.5, 22, 1.4, 'O')
    # palms
    def palm(px, h, lean):
        for i in range(h):
            xx = px + round(lean * i / h); put(xx, ground - 1 - i, 'G'); put(xx + 1, ground - 1 - i, 'G' if i % 3 else 'O')
        tx, ty = px + lean, ground - h
        for ang in (-160, -125, -90, -55, -20, 15, 195):
            a = math.radians(ang)
            for r in range(1, 10):
                fx = round(tx + math.cos(a) * r); fy = round(ty + math.sin(a) * r * .6 + (r * r) * .07)
                put(fx, fy, 'G' if r > 6 else 'P'); put(fx, fy + 1, 'P')
        rect(tx - 1, ty, tx + 2, ty + 2, 'O')
    if landmark:
        palm(76, 22, 3); palm(94, 16, -2); palm(262, 19, 2)
    else:
        for tx in (40, 84, 150, 262):
            rect(tx, ground - 9, tx + 2, ground, 'G'); disc(tx + 1, ground - 12, 5, 'P'); disc(tx + 2, ground - 13, 2.5, 'G')
    # bushes
    for bx in (60, 70, 100, 112, 166, 300):
        disc(bx, ground - 1, 4, 'P', 2.5); disc(bx + 2, ground - 2, 2.5, 'G', 1.6)
    # ground & water
    rect(0, ground, W, ground + 2, 'G')
    rect(0, ground + 2, W, H, 'L')
    for _ in range(40):
        x = R.randrange(0, W - 6); y = R.randrange(ground + 3, H - 1)
        rect(x, y, x + R.randrange(2, 7), y + 1, 'W')
    # reflections of towers
    if landmark:
        for y in range(ground + 3, H, 2):
            put(142, y, 'B'); put(129, y, 'B')
    body = _paths([''.join(r) for r in g], 'LYBPWGO')
    label = 'Kuwait Towers' if landmark else 'City skyline'
    return (f'<svg class="skyline" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMax slice" shape-rendering="crispEdges" '
            f'role="img" aria-label="{label}">{body}</svg>')


if __name__ == '__main__':
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    open(f'{out}/wordmark.svg', 'w').write(wordmark().replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" ', 1))
    open(f'{out}/kuwait-towers.svg', 'w').write(towers().replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" ', 1))
    print('ok')
