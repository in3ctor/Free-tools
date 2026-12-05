"""IN3CTOR Pixel Icons — hand-drawn pixel art on a 32×32 grid (authored as 16×16 big pixels, each 2×2 units).

Legend:  O outline (dark green)   P pistachio   L light pistachio   W off-white   G green   . empty
Category icons get an automatic 1-pixel geometric drop shadow (bottom-right).
Colours come from CSS variables so the same sprite works in light and dark mode:
  --px-o --px-p --px-l --px-w --px-g --px-s
"""

ICONS = {}

def icon(name, rows, shadow=False):
    ICONS[name] = (rows, shadow)

# ---------------------------------------------------------------- categories
icon('qr', """
OOOOOWOWOWOOOOO
OWWWOWWOWWOWWWO
OWPWOWOWWWOWPWO
OWWWOWWWOWOWWWO
OOOOOWOWOWOOOOO
WWWWWWWOWWWWWWW
OWOOWOOWOWOOWOW
WOWWOWWOOWWOWOO
OOWOWOWWWOWWOWO
WWWWWWOWOWOWWOW
OOOOOWWOWWOOWOO
OWWWOWOOWOWWOWW
OWPWOWWOWOOWWOO
OWWWOWOWWWOWOWO
OOOOOWWOWOWOOWO
""", True)

icon('images', """
OOOOOOOOOOOOOO
OWWWWWWWWWWWWO
OWWWWWWWWPPWWO
OWWWWWWWWPPWWO
OWWWWWWWWWWWWO
OWWWWOWWWWWWWO
OWWWOPOWWWWWWO
OWWOPPPOWWOWWO
OWOPPPPPOOGOWO
OOPPPPPPPGGGOO
OGGGGGGGGGGGGO
OOOOOOOOOOOOOO
""", True)

icon('pdf', """
OOOOOOOOO...
OWWWWWWWOO..
OWWWWWWWOWO.
OWOOOOWWOOOO
OWWWWWWWWWWO
OWOOOOOOOWWO
OWWWWWWWWWWO
OOOOOOOOOOOO
OPWPPWPPWPPO
OPWPPWPPWPPO
OOOOOOOOOOOO
OWWWWWWWWWWO
OOOOOOOOOOOO
""", True)

icon('text', """
OOOOOOOOOOOO
OPPPPPPPPPPO
OPPPPPPPPPPO
OOOOOPPOOOOO
....OPPO....
....OPPO....
....OPPO....
....OPPO....
....OPPO....
...OOPPOO...
...OPPPPO...
...OOOOOO...
""", True)

icon('dev', """
OOOOOOOOOOOOOO
OGGGGGGGGGGGGO
OGWGWGWGGGGGGO
OOOOOOOOOOOOOO
OWWWWWWWWWWWWO
OWWWOWWWWOWWWO
OWWOWWWWOWOWWO
OWOWWWWOWWWOWO
OWWOWWWOWWOWWO
OWWWOWOWWOWWWO
OWWWWWWWWWWWWO
OOOOOOOOOOOOOO
""", True)

icon('convert', """
.........OO...
OOOOOOOOOOPO..
OPPPPPPPPPPPO.
OOOOOOOOOOPO..
.........OO...
..............
...OO.........
..OLOOOOOOOOOO
.OLLLLLLLLLLLO
..OLOOOOOOOOOO
...OO.........
""", True)

icon('calc', """
OOOOOOOOOOOO
OGGGGGGGGGGO
OGWWWWWWWWGO
OGWWWWWWOWGO
OGGGGGGGGGGO
OWWWWWWWWWWO
OWPPWPPWPPWO
OWPPWPPWPPWO
OWWWWWWWWWWO
OWPPWPPWPPWO
OWPPWPPWPPWO
OWWWWWWWWWWO
OWPPWPPWOOWO
OWWWWWWWWWWO
OOOOOOOOOOOO
""", True)

icon('security', """
.....OOOO.....
...OOPPPPOO...
OOOPPPPPPPPOOO
OPPPPPPPPPPPPO
OPPPPPPPPPOPPO
OPPPPPPPPOOPPO
OPPOPPPPOOPPPO
OPPOOPPOOPPPPO
.OPPOOOOPPPPO.
.OPPPOOPPPPPO.
..OPPPPPPPPO..
...OOPPPPOO...
.....OOOO.....
""", True)

icon('design', """
....OOOOOO....
..OOWWWWWWOO..
.OWWPPWWGGWWO.
OWWWPPWWGGWWWO
OWLLWWWWWWOOWO
OWLLWWWWWWOOWO
OWWWWWWWWWWWWO
OWWWOOWWWWWWWO
.OWO..OWWWWWO.
.OWWOOWWWWWO..
..OOWWWWWWO...
....OOOOOO....
""", True)

icon('media', """
OOOOOOOOOOOOOO
OGWGWGWGWGWGWO
OOOOOOOOOOOOOO
OWWWWWWWWWWWWO
OWWWWOWWWWWWWO
OWWWWOOWWWWWWO
OWWWWOPOOWWWWO
OWWWWOPPPOWWWO
OWWWWOPOOWWWWO
OWWWWOOWWWWWWO
OWWWWOWWWWWWWO
OWWWWWWWWWWWWO
OOOOOOOOOOOOOO
""", True)

icon('utilities', """
..OO....OO..
OOOOOOOOOOOO
OGGGGGGGGGGO
OGGGGGGGGGGO
OOOOOOOOOOOO
OWWWWWWWWWWO
OWPPWPPWPPWO
OWWWWWWWWWWO
OWPPWPPWOOWO
OWWWWWWWWWWO
OWPPWPPWPPWO
OWWWWWWWWWWO
OOOOOOOOOOOO
""", True)

icon('social', """
..........OO..
........OOPO..
......OOPPPO..
OOOOOOPPPPPO.O
OWWWWOPPPPPO..
OWWWWOPPPPPO.O
OOOOOOPPPPPO..
..OPO.OOPPPO.O
..OPO...OOPO..
..OOO.....OO..
""", True)

icon('language', """
OOOOOOOOO.....
OWWWOWWWO.....
OWWOWOWWO.....
OWWOOOWWO.....
OWWOWOWWOOOOOO
OOOOOOOOOPPPPO
.OO.....OPPOPO
.O......OPOPPO
........OPPPPO
........OPOOPO
........OOOOOO
...........OO.
............O.
""", True)

# ---------------------------------------------------------------- interface (no shadow)
icon('search', """
...OOOOO.....
..OWWWWWO....
.OWWLLWWWO...
.OWLWWWWWO...
.OWWWWWWWO...
.OWWWWWWWO...
..OWWWWWO....
...OOOOOOO...
........OOO..
.........OOO.
..........OOO
...........OO
""")

icon('menu', """
OOOOOOOOOOOO
OPPPPPPPPPPO
OOOOOOOOOOOO
............
OOOOOOOOOOOO
OPPPPPPPPPPO
OOOOOOOOOOOO
............
OOOOOOOOOOOO
OPPPPPPPPPPO
OOOOOOOOOOOO
""")

icon('sidebar', """
OOOOOOOOOOOOOO
OPPPPOWWWWWWWO
OPOOPOWWWWWWWO
OPPPPOWWWWWWWO
OPOOPOWWWWWWWO
OPPPPOWWWWWWWO
OPOOPOWWWWWWWO
OPPPPOWWWWWWWO
OPPPPOWWWWWWWO
OOOOOOOOOOOOOO
""")

icon('chevron-left', """
....OO
...OO.
..OO..
.OO...
OO....
.OO...
..OO..
...OO.
....OO
""")

icon('chevron-right', """
OO....
.OO...
..OO..
...OO.
....OO
...OO.
..OO..
.OO...
OO....
""")

icon('arrow-right', """
......OO....
......OOO...
OOOOOOOOOO..
OOOOOOOOOOO.
OOOOOOOOOO..
......OOO...
......OO....
""")

icon('arrow-left', """
....OO......
...OOO......
..OOOOOOOOOO
.OOOOOOOOOOO
..OOOOOOOOOO
...OOO......
....OO......
""")

icon('settings', """
.....OO.....
..OO.OO.OO..
..OOOOOOOO..
...OPPPPO...
OOOOPWWPOOOO
OOOPWOOWPOOO
...PWOOWP...
OOOOPWWPOOOO
...OPPPPO...
..OOOOOOOO..
..OO.OO.OO..
.....OO.....
""")

icon('star', """
.....OO.....
.....OO.....
....OPPO....
OOOOOPPOOOOO
.OPPPPPPPPO.
..OPPPPPPO..
...OPPPPO...
..OPPOOPPO..
..OPO..OPO..
.OO.....OO..
""")

icon('star-outline', """
.....OO.....
.....OO.....
....OWWO....
OOOOOWWOOOOO
.OWWWWWWWWO.
..OWWWWWWO..
...OWWWWO...
..OWWOOWWO..
..OWO..OWO..
.OO.....OO..
""")

icon('moon', """
....OOOO....
..OOPPOO....
.OPPPO......
.OPPO.......
OPPPO.......
OPPPO.......
OPPPPO......
.OPPPPOO..O.
.OPPPPPPOOO.
..OOPPPPPO..
....OOOOO...
""")

icon('sun', """
.....OO.....
.O...OO...O.
..O......O..
....OOOO....
...OPPPPO...
OO.OPPPPO.OO
OO.OPPPPO.OO
...OPPPPO...
....OOOO....
..O......O..
.O...OO...O.
.....OO.....
""")

icon('globe', """
....OOOOO....
..OOWWOWWOO..
.OWWWOWOWWWO.
.OWWWOWOWWWO.
OOOOOOOOOOOOO
OWWWOWWWOWWWO
OWWWOWWWOWWWO
OOOOOOOOOOOOO
.OWWWOWOWWWO.
.OWWWOWOWWWO.
..OOWWOWWOO..
....OOOOO....
""")

icon('home', """
.....OO.....
....OPPO....
...OPPPPO...
..OPPPPPPO..
.OPPPPPPPPO.
OOOOOOOOOOOO
.OWWWWWWWWO.
.OWWWOOWWWO.
.OWWWOPOWWO.
.OWWWOPOWWO.
.OOOOOOOOOO.
""")

icon('grid', """
OOOOO..OOOOO
OPPPO..OPPPO
OPPPO..OPPPO
OOOOO..OOOOO
............
............
OOOOO..OOOOO
OPPPO..OPPPO
OPPPO..OPPPO
OOOOO..OOOOO
""")

icon('close', """
OO......OO
OOO....OOO
.OOO..OOO.
..OOOOOO..
...OOOO...
..OOOOOO..
.OOO..OOO.
OOO....OOO
OO......OO
""")

icon('download', """
....OOOO....
....OPPO....
....OPPO....
....OPPO....
.OOOOPPOOOO.
..OPPPPPPO..
...OPPPPO...
....OPPO....
.....OO.....
O..........O
OOOOOOOOOOOO
""")

icon('upload', """
.....OO.....
....OPPO....
...OPPPPO...
..OPPPPPPO..
.OOOOPPOOOO.
....OPPO....
....OPPO....
....OOOO....
............
O..........O
OOOOOOOOOOOO
""")

icon('copy', """
....OOOOOOO
....OWWWWWO
OOOOOOWWWWO
OPPPPPOWWWO
OPPPPPOWWWO
OPPPPPOWWWO
OPPPPPOOOOO
OPPPPPO....
OPPPPPO....
OOOOOOO....
""")

icon('mail', """
OOOOOOOOOOOOOO
OOWWWWWWWWWWOO
OWOWWWWWWWWOWO
OWWOOWWWWOOWWO
OWWWWOOOOWWWWO
OWWWWWWWWWWWWO
OWWWWWWWWWWWWO
OOOOOOOOOOOOOO
""")

icon('coffee', """
..O..O..O...
...O..O..O..
............
OOOOOOOOOO..
OWWWWWWWWOOO
OPPPPPPPPO.O
OPPPPPPPPO.O
OPPPPPPPPOOO
.OPPPPPPO...
..OOOOOO....
OOOOOOOOOOO.
""")

icon('external', """
......OOOOOO
.......OOPPO
.....OOOPPPO
OOOOOOOPPOPO
OWWWOOPPO.OO
OWWOOPPO....
OWWOPPO..OO.
OWWOOO..OWO.
OWWWWWWWWWO.
OOOOOOOOOOO.
""")

icon('folder', """
OOOOO.......
OPPPPOOOOOOO
OPPPPPPPPPPO
OOOOOOOOOOOO
OWWWWWWWWWWO
OWWWWWWWWWWO
OWWWWWWWWWWO
OWWWWWWWWWWO
OOOOOOOOOOOO
""")

icon('user', """
...OOOOOO...
..OPPPPPPO..
..OPPPPPPO..
..OPPPPPPO..
...OOOOOO...
............
.OOOOOOOOOO.
OPPPPPPPPPPO
OPPPPPPPPPPO
OOOOOOOOOOOO
""")

icon('users', """
...OOOO......
..OPPPPO.....
..OPPPPO.OOO.
...OOOO.OLLLO
........OLLLO
.OOOOOO..OOO.
OPPPPPPO.....
OPPPPPPOOOOO.
OPPPPPPOLLLLO
OOOOOOOOOOOOO
""")

icon('check', """
..........OO
.........OOO
........OOO.
OO.....OOO..
OOO...OOO...
.OOO.OOO....
..OOOOO.....
...OOO......
""")

icon('lock', """
...OOOOOO...
..OO....OO..
..O......O..
..O......O..
OOOOOOOOOOOO
OPPPPPPPPPPO
OPPPPOOPPPPO
OPPPPOOPPPPO
OPPPPPOPPPPO
OPPPPPPPPPPO
OOOOOOOOOOOO
""")

icon('bolt', """
.......OOOO
......OPPO.
.....OPPO..
....OPPO...
...OPPOOOO.
..OPPPPPPO.
.OOOOPPPO..
....OPPO...
...OPPO....
..OPPO.....
.OPO.......
OOO........
""")

icon('shield', """
.....OOOO.....
...OOWWWWOO...
OOOWWWWWWWWOOO
OWWWWWWWWWWWWO
OWWWWWWWWWOWWO
OWWWWWWWWOOWWO
OWWOWWWWOOWWWO
OWWOOWWOOWWWWO
.OWWOOOOWWWWO.
.OWWWOOWWWWWO.
..OWWWWWWWWO..
...OOWWWWOO...
.....OOOO.....
""")

icon('box', """
....OOOOOO....
..OOPPPPPPOO..
OOPPPPPPPPPPOO
OOOOPPPPPPOOOO
OWWWOOOOOOLLLO
OWWWWWWOLLLLLO
OWWWWWWOLLLLLO
OWWWWWWOLLLLLO
OOWWWWWOLLLLOO
..OOWWWOLLOO..
....OOOOOO....
""")

icon('layers', """
.....OOOO.....
...OOPPPPOO...
.OOPPPPPPPPOO.
OPPPPPPPPPPPPO
.OOPPPPPPPPOO.
O..OOPPPPOO..O
OLO..OOOO..OLO
.OOLO....OLOO.
O..OOLLLLOO..O
OWO..OOOO..OWO
.OOWO....OWOO.
...OOWWWWOO...
.....OOOO.....
""")

icon('fire', """
.....OO.....
....OPPO....
...OPPPO....
..OPPPPPO.O.
..OPPPPPOOPO
.OPPPWWPPPPO
.OPPWWWWPPPO
OPPPWWWWWPPO
OPPWWWWWWPPO
.OPWWWWWWPO.
..OOWWWWOO..
....OOOO....
""")

icon('heart', """
.OOOO..OOOO.
OPPPPOOPPPPO
OPWPPPPPPPPO
OPPPPPPPPPPO
.OPPPPPPPPO.
..OPPPPPPO..
...OPPPPO...
....OPPO....
.....OO.....
""")

icon('plus', """
....OO....
....OO....
....OO....
OOOOOOOOOO
OOOOOOOOOO
....OO....
....OO....
....OO....
""")

icon('tools', """
OO.......OOO
OPO.....OPPO
.OPO...OPPO.
..OPO.OPPO..
...OPOPPO...
....OPPO....
...OOOOPO...
..OPPO.OPO..
.OPPO...OPO.
OPPO.....OPO
OOO.......OO
""")


# ---------------------------------------------------------------- rendering
PAL = {'O': 'o', 'P': 'p', 'L': 'l', 'W': 'w', 'G': 'g', 'S': 's'}
DEFAULTS = {'o': '#20351E', 'p': '#A8C66C', 'l': '#DCE8B9', 'w': '#FFFDF6', 'g': '#52763C', 's': '#A8C66C'}
BOX = 15  # content box; 1 cell left for shadow


def _grid(rows, shadow):
    lines = [l for l in rows.strip('\n').split('\n')]
    w = max(len(l) for l in lines); h = len(lines)
    if w > BOX or h > BOX:
        raise ValueError(f'icon too big {w}x{h}')
    g = [['.'] * 16 for _ in range(16)]
    ox = (BOX - w + (0 if shadow else 1)) // 2
    oy = (BOX - h + (0 if shadow else 1)) // 2
    for y, l in enumerate(lines):
        for x, c in enumerate(l.ljust(w, '.')):
            if c != '.':
                g[oy + y][ox + x] = c
    if shadow:
        filled = {(y, x) for y in range(16) for x in range(16) if g[y][x] != '.'}
        for (y, x) in filled:
            if y + 1 < 16 and x + 1 < 16 and (y + 1, x + 1) not in filled:
                g[y + 1][x + 1] = 'S'
    return g


def symbol(name, idprefix='px-'):
    rows, shadow = ICONS[name]
    g = _grid(rows, shadow)
    out = []
    for key in 'SLWPGO':  # paint order (shadow first)
        rects = []
        for y in range(16):
            x = 0
            while x < 16:
                if g[y][x] == key:
                    s = x
                    while x < 16 and g[y][x] == key:
                        x += 1
                    rects.append(f'M{s*2} {y*2}h{(x-s)*2}v2h-{(x-s)*2}z')
                else:
                    x += 1
        if rects:
            v = PAL[key]
            out.append(f'<path style="fill:var(--px-{v},{DEFAULTS[v]})" d="{"".join(rects)}"/>')
    return f'<symbol id="{idprefix}{name}" viewBox="0 0 32 32">{"".join(out)}</symbol>'


def sprite():
    return ('<svg xmlns="http://www.w3.org/2000/svg" style="display:none">'
            + ''.join(symbol(n) for n in ICONS) + '</svg>')


CSS = """
:root{--px-o:#20351E;--px-p:#A8C66C;--px-l:#DCE8B9;--px-w:#FFFDF6;--px-g:#52763C;--px-s:#C9DB9A}
@media (prefers-color-scheme:dark){:root{--px-o:#DCE8B9;--px-p:#52763C;--px-l:#2E4A28;--px-w:#1B2A19;--px-g:#A8C66C;--px-s:#2B3F26}}
:root[data-theme=light]{--px-o:#20351E;--px-p:#A8C66C;--px-l:#DCE8B9;--px-w:#FFFDF6;--px-g:#52763C;--px-s:#C9DB9A}
:root[data-theme=dark]{--px-o:#DCE8B9;--px-p:#52763C;--px-l:#2E4A28;--px-w:#1B2A19;--px-g:#A8C66C;--px-s:#2B3F26}
.px{display:inline-block;flex:none;vertical-align:middle;shape-rendering:crispEdges;width:var(--px-size,16px);height:var(--px-size,16px)}
"""


def PixelIcon(name, size=16, cls='', href='/assets/pixel-icons.svg'):
    """Reusable component: returns inline <svg> markup for one icon."""
    return (f'<svg class="px{(" " + cls) if cls else ""}" width="{size}" height="{size}" viewBox="0 0 32 32" aria-hidden="true">'
            f'<use href="{href}#px-{name}"/></svg>')
