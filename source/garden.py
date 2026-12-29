"""Draw the Day to Night garden as a self-contained, script-free profile image."""

import math
import random
import re
from collections import Counter, defaultdict
from datetime import date
from html import escape
from math import log1p


def txt(x, y, t, s, fill, w=600, anchor="start", style="", font="Arial, Helvetica, sans-serif"):
    return f'<text x="{x}" y="{y}" font-family="{font}" font-weight="{w}" text-anchor="{anchor}" font-size="{s}" fill="{fill}" {style}>{escape(str(t))}</text>'


def path(d, c, attr=""):
    return f'<path fill="{c}" d="{d}" {attr}/>'


def box(x, y, w, h, c, r=0, attr=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" rx="{r}" {attr}/>'


def group(tr, stuff, attr=""):
    return f'<g transform="{tr}" {attr}>{stuff}</g>'


def garden(records, merges):
    """Use the same public calendar and UTC merge dates as the cover."""
    days = [(date.fromisoformat(day), count) for day, count in records]
    mcount = Counter({date.fromisoformat(day): n for day, n in merges.items()})
    total = sum(n for _, n in days)
    active = sum(bool(n) for _, n in days)
    dates = f"{days[0][0].strftime('%d %b %Y')} – {days[-1][0].strftime('%d %b %Y')}"
    months = defaultdict(list)
    for i, (day, n) in enumerate(days):
        months[day.replace(day=1)].append((i, n))

    def daily(day, n, code):
        return (
            f'<g data-date="{day}" data-count="{n}" data-merges="{mcount[day]}"><title>{day.strftime("%d %b %Y")} · {n} contributions · {mcount[day]} external PRs merged</title>'
            + code
            + "</g>"
        )

    width, height = 1260, 488
    rng = random.Random(1238)
    css = []

    def draw(grid, color, unit=1):
        fills = defaultdict(list)
        for y, row in enumerate(grid.strip("\n").split("\n")):
            for run in re.finditer(r"([^ .])\1*", row):
                ch = run[1]
                w = len(run[0])
                fills[color[ch]].append(f"M{run.start()} {y}h{w}v1h-{w}Z")
        return group(f"scale({unit})", "".join(path("".join(d), c) for c, d in fills.items()))

    def at(x, y, s, scale=1):
        return group(f"translate({x:.2f} {y:.2f}) scale({scale})", s)

    def animated(cls, s, extra=""):
        return f'<g class="{cls}" {extra}>{s}</g>'

    def seq(name, frames, duration):
        result = ""
        for i, code in enumerate(frames):
            cls = name + str(i)
            pct = i * 100 / len(frames)
            end = (i + 1) * 100 / len(frames)
            result += animated(cls, code, 'opacity="0"' if i else "")
            css.append(
                f".{cls}{{animation:{cls} {duration}s steps(1,end) infinite}}@keyframes {cls}{{0%{{opacity:0}}{pct}%{{opacity:1}}{end}%{{opacity:0}}}}"
            )
        return result

    # Hand-drawn sprite. One pixel is three SVG units. Feet hit the top of the grid.
    c = {
        "o": "#091420",
        "h": "#182339",
        "j": "#304563",
        "k": "#4d6990",
        "a": "#bd704f",
        "b": "#eb9e67",
        "f": "#ffc38c",
        "w": "#f4f5dd",
        "t": "#5cd8ef",
        "s": "#238cb9",
        "d": "#205780",
        "g": "#ffd260",
        "r": "#d85b42",
        "e": "#783f41",
        "p": "#354361",
        "l": "#7090a2",
    }
    head = draw(
        """
.......oooo..ooo
.....oojhjhoohjhoo
...oohkhhhohjjhhjho
..ohjhhjhhhjhhohhhoo
.ohkhhhhojhhhohhhjhho
.ohhhjoohhhohhhjhhohho
ohhjhhhhohhhohhhohhoho
ohhhohhoahhooahobhhooo
.ohhhhoabbboabbbfohoo
.ohhhoabfffffffffbo
..ohhoabfffoofffoofo
.oabboabfffwofffwofo
.oaabbbbfffwofffwofo
..oooabbfffaffffffbo
....oabbfffffeeefbo
.....oaaabffffffbo
......oaaaabbbbbo
......oooaaaoooo
""",
        c,
    )
    torso = draw(
        """
......odttboaoo
...oooossttwwsto
..orrrossttwwssto
.ogrrrossttwwwsto
.ogeeoodsstwwwwso
.orrroddsstwwwsto
..oeooodssdwwwwdo
...o.oodssddssddo
......oooohhhhoo
""",
        c,
    )
    hand = draw(
        """
...oo
..otto
.otttso
.osssdo
.oobbo
oafffo
oabbo
.ooo
""",
        c,
    )
    legs = [
        """
.....oo.....oooo
.o..oppohhhooppo
owooopphhoo.oppplo
owhhhhoo....ooppwwo
.owwoo........owwwo
..oo...........ooo
""",
        """
.......ohhhpppo
.......opphppo
......owopppo
.....owwooppo
......oo.owwwo
.........ooooo
""",
        """
.....oooo....oo
.....opppohhohoo.o
....opppooohhhhoowo
...olppo...oohhhowo
..owwwo......oowwo
..oooo.........oo
""",
        """
.......ohhhpppo
.......ohhhppo
.......ophhooo
.......owwhhwwo
........owwwwo
........ooooo
""",
    ]
    arms = [
        "translate(2 0) rotate(36 5 2)",
        "translate(5 0) rotate(-3 5 2)",
        "translate(6 4) rotate(-122 5 1)",
        "translate(3 1) rotate(-30 5 2)",
    ]
    frames = []
    for j in range(4):
        offset = j % 2
        body = at(0, offset, at(1, 15, torso) + head + at(2, 17, group(arms[j], hand)))
        frames.append(at(0, 23, draw(legs[j], c)) + body)
    runner = at(-31, -87, seq("pace", frames, 0.46), 3)
    catpalette = {"o": "#091420", "g": "#b8ccdc", "w": "#fffae9", "e": "#cf8578", "a": "#faad4a"}
    cat = draw(
        """
...........o....o
...........owo.owo
...........oewwweo
.oo......oowwwwwwo
owwo..ooowwwowwowo
.owooowwwwwwowwowo
..ogwwwwwwwwwwweo
...ogwwwwwwwwggo
....ogggggggoo
""",
        catpalette,
    )
    catsteps = []
    for k, feet in enumerate(["...owwo....oowwo", ".....owo...owo", "......owwoowwo", "...owwo....owwo"]):
        catsteps.append(at(0, -(k % 2), cat + at(0, 9, draw(feet, catpalette))))
    kitty = at(-21, -24, seq("scamper", catsteps, 0.34), 2.4)
    gem = draw(
        """
..g..
.gyg.
gywyg
.gyg.
..g..
""",
        {"g": "#d98922", "y": "#ffdc57", "w": "#fffeda"},
    )
    plant = {
        "s": "#348c59",
        "l": "#75cf74",
        "d": "#1c603c",
        "w": "#fff4da",
        "y": "#ffcd58",
        "p": "#ff8d84",
        "a": "#ce555c",
        "b": "#85d0ee",
    }
    bush = draw(
        """
....l
...ll....l
.l.ls...ll
.lslss.ls
..lsdssl
..dsddsd
""",
        plant,
    )
    fungi = draw(
        """
...aaa
..pppaa
.pwppwpa
appppppaa
.aaawwaa
...ww
...ww
""",
        plant,
    )
    # Position an arc over each separate group of merge weeks. Additional gold
    # markers stay in their precise cells, including overlapping streaks.
    x0 = 68
    ground = 226
    # Preserve weekday positions if the graph starts partway through a week.
    pad = (days[0][0].weekday() + 1) % 7
    weeks = [[] for _ in range((len(days) + pad + 6) // 7)]
    for i, entry in enumerate(days):
        weeks[(pad + i) // 7].append(entry)
    step = min(22, 1166 / len(weeks))
    wmerged = [i for i, w in enumerate(weeks) if any(mcount[d] for d, n in w)]
    jumps = []
    for j in wmerged:
        if not jumps or j >= jumps[-1] + 4:
            jumps.append(j)

    def X(i):
        return x0 + step * i + 10

    # All location-dependent cues share one timeline. No JS in the artwork.
    start = -66
    finish = 1410
    distance = finish - start
    seconds = 18

    def pct(x):
        return 100 * (x - start) / distance

    def loop(cls, stops, mode="linear"):
        css.append(
            f".{cls}{{animation:{cls} {seconds}s {mode} -5s infinite}}@keyframes {cls}{{"
            + "".join(f"{t:.4f}%{{{v}}}" for t, v in stops)
            + "}"
        )

    def mov(x, y=0):
        return f"transform:translate({x:.2f}px,{y:.2f}px)"

    def opa(a):
        return f"opacity:{a}"

    def arcpath(cls, points, delay=0):
        seqs = []
        for cx, w, h in points:
            for k in range(-6, 7):
                seqs.append((pct(cx + delay + w * k / 6), mov(0, -h * (1 - (k / 6) ** 2))))
        loop(cls, [(0, mov(0))] + seqs + [(100, mov(0))])

    def use(key, x=0, y=0):
        return f'<use href="#{key}" x="{x}" y="{y}"/>'

    def defn(key, code):
        return f'<g id="{key}">{code}</g>'

    def pixel_disk(radius, color, px=4):
        ss = ""
        for y in range(-radius, radius):
            xx = round(math.sqrt(radius**2 - (y + 0.5) ** 2))
            ss += f"M{-px * xx} {y * px}h{2 * px * xx}v{px}h-{2 * px * xx}Z"
        return path(ss, color)

    def grad(key, colors):
        return (
            f'<linearGradient id="{key}" x1="0" y1="0" x2="0" y2="1">'
            + "".join(f'<stop offset="{pos}%" stop-color="{color}"/>' for pos, color in colors)
            + "</linearGradient>"
        )

    def ridge(key, mean, ampl, shift):
        def y(x):
            return (
                round(
                    (
                        mean
                        + ampl
                        * (
                            math.sin(x * 0.012 + shift)
                            + 0.55 * math.sin(0.024 * x + shift * 4)
                            + 0.26 * math.sin(x * 0.051 + shift * 2)
                        )
                    )
                    / 4
                )
                * 4
            )

        d = f"M0 226V{y(0)}"
        for x in range(4, 1268, 4):
            if y(x) != y(x - 4):
                d += f"H{x}V{y(x)}"
        return f'<path id="{key}" d="{d}H1264V226Z"/>'

    # All motifs are drawn with stepped pixels. The scenery is clipped well above the data.
    defs = grad("evening", [(0, "#131933"), (38, "#2b3560"), (75, "#495891"), (100, "#7b8497")])
    defs += grad("noon", [(0, "#2676a1"), (55, "#4da0bc"), (100, "#a4d6bd")])
    defs += grad("honey", [(0, "#5d629e"), (47, "#c37386"), (78, "#ffab76"), (100, "#ffdb86")])
    defs += '<clipPath id="strip"><rect width="1260" height="226" rx="4"/></clipPath>'
    defs += ridge("far", 161, 16, 4) + ridge("close", 188, 10, 2)
    cloud = "M0 0h8v-4h18v-6h12v-10h12v-8h28v5h8v8h13v-4h19v6h12v8h16V0Zm-31 9h61v4h-61zm168 1h44v4h-44z"
    defs += defn("puff", path(cloud, "currentColor"))
    # Evergreen silhouettes are constructed on the pixel grid.
    pine = draw(
        """
......v
.....vvv
.....vvv
....vvvvv
...vvvvvvv
.....vvv
....vvvvv
...vvvvvvv
..vvvvvvvvv
....vvvvv
...vvvvvvv
..vvvvvvvvv
.vvvvvvvvvvv
...vvvvvvv
..vvvvvvvvv
.vvvvvvvvvvv
vvvvvvvvvvvvv
.....vvv
.....vvv
.....vvv
""",
        {"v": "currentColor"},
    )
    defs += defn("fir", pine)
    trees = ""
    for i in range(68):
        x = i * 19
        size = round(
            1.2 + rng.random() * 1.25 + 0.8 * abs(math.sin(x / 85)) + (1 if x < 100 or x > 1150 else 0), 2
        )
        trees += at(x - 16, 213 - size * 20, use("fir"), size)
    defs += defn("woods", trees)
    scene = box(0, 0, width, 226, "url(#evening)")
    stars = ""
    for i in range(92):
        x = rng.randrange(1, 1256, 4)
        y = rng.randrange(8, 146, 4)
        thing = (
            box(-1, -1, rng.choice([2, 3]), 3, "#dcf8ff")
            if i % 8
            else path("M-1-6H2V-1H6V2H2V6H-1V2H-5V-1H-1Z", "#fff4c8")
        )
        stars += at(x, y, animated("twinkle", thing, f'style="animation-delay:-{i % 15 / 4}s"'))
    scene += stars
    moon = draw(
        """
......wwwww
....wwwyy
...wwwyy
..wwwyy
.wwwwy
.wwwww
wwwwww
wwwwww
wwwwwwy
wwwwwww
.wwwwwwwy
.wwwwwwwwwwy.....w
..wwwwwwwwwwwwwww
...wwwwwwwwwwwww
....wwwwwwwwwww
......wwwwwww
""",
        {"w": "#fff4cc", "y": "#f6d59e"},
        4,
    )
    scene += at(753, 22, animated("moon", moon))
    css += [
        ".twinkle{animation:shimmer 2s ease-in-out infinite alternate}@keyframes shimmer{0%{opacity:.18}100%{opacity:1}}"
    ]
    loop(
        "moon",
        [
            (0, mov(0)),
            (30, mov(80, 148)),
            (59, mov(-110, 144)),
            (75, mov(-70, 32)),
            (88, mov(-32, 2)),
            (100, mov(0)),
        ],
        "ease-in-out",
    )
    scene += animated("warm", box(0, 0, width, 226, "url(#honey)"), 'opacity="0"')
    scene += animated("daylight", box(0, 0, width, 226, "url(#noon)"), 'opacity="0"')
    loop(
        "warm",
        [
            (0, opa(0)),
            (8, opa(0.95)),
            (21, opa(1)),
            (56, opa(1)),
            (65, opa(0.96)),
            (78, opa(0)),
            (100, opa(0)),
        ],
        "ease-in-out",
    )
    loop(
        "daylight",
        [(0, opa(0)), (8, opa(0)), (23, opa(1)), (39, opa(1)), (60, opa(0)), (100, opa(0))],
        "ease-in-out",
    )
    sun = (
        group("scale(1)", pixel_disk(14, "#fff7b5"), 'opacity=".14"')
        + pixel_disk(10, "#fff2b0")
        + pixel_disk(8, "#fff8d2")
    )
    scene += animated("sun", sun, 'transform="translate(365 300)"')
    loop(
        "sun",
        [
            (0, mov(100, 300)),
            (6, mov(131, 164)),
            (18, mov(221, 84)),
            (26, mov(292, 64)),
            (36, mov(381, 54)),
            (46, mov(478, 64)),
            (57, mov(565, 116)),
            (69, mov(671, 216)),
            (74, mov(712, 300)),
            (100, mov(712, 300)),
        ],
    )
    for i, speed in enumerate((96, 58)):
        bank = ""
        for x, y, s in (
            [(15, 66, 0.76), (335, 105, 0.74), (690, 43, 1.08), (1110, 80, 0.75)]
            if not i
            else [(24, 130, 0.93), (445, 45, 0.66), (779, 110, 1.32), (1163, 131, 0.84)]
        ):
            bank += at(x, y, use("puff"), s)
        defs += defn(f"clouds{i}", bank)
        css += [
            f".breeze{i}{{animation:wind {speed}s linear -{8 if i else 22}s infinite}}@keyframes wind{{to{{transform:translateX(-1400px)}}}}"
        ]
        scene += animated(
            f"breeze{i}",
            use("clouds" + str(i)) + use("clouds" + str(i), 1400),
            f'color="#ffe9b9" opacity="{0.24 if i else 0.14}"',
        )
    meteor = path("M0 0h8v4H0ZM7 0v-4h9v4ZM17-4v-4h8v4Z", "#fff9db") + path(
        "M26-8v-4h9v4ZM36-12v-4h9v4ZM49-17v-3h6v3Z", "#79d7de"
    )
    loop(
        "meteor",
        [
            (0, opa(0)),
            (77, opa(0) + ";" + mov(782, -10)),
            (78, opa(1) + ";" + mov(696, 25)),
            (81, opa(1) + ";" + mov(428, 132)),
            (82, opa(0) + ";" + mov(353, 162)),
            (100, opa(0)),
        ],
    )
    scene += animated("meteor", meteor, 'opacity="0"')

    def landscape(one, two, three):
        return (
            f'<g fill="{one}">'
            + use("far")
            + f'</g><g fill="{two}">'
            + use("close")
            + f'</g><g color="{three}">'
            + use("woods")
            + box(0, 207, 1260, 21, three)
            + "</g>"
        )

    scene += landscape("#323c67", "#1e3653", "#132c3e")
    scene += animated("warm", landscape("#925276", "#694369", "#303052"), 'opacity="0"')
    scene += animated("daylight", landscape("#478397", "#297372", "#19535a"), 'opacity="0"')
    for x, s in [(-36, 7.6), (13, 4.6), (1178, 5.1), (1210, 8.4), (86, 2.5), (1110, 2.4)]:
        scene += at(x, 228 - s * 20, use("fir"), s).replace(
            "<g transform", '<g color="#0c2632" transform', 1
        )
    for i in range(19):
        x = rng.randint(65, 1190)
        y = rng.randint(121, 212)
        scene += at(
            x,
            y,
            animated(
                "firefly",
                box(0, 0, 4, 4, "#faff9b") + box(-3, -3, 10, 10, "#ebf891", attr='opacity=".18"'),
                f'style="animation-delay:-{i * 0.59:.2f}s"',
            ),
        )
    css += [
        ".firefly{animation:float 5s ease-in-out alternate infinite}@keyframes float{0%{opacity:.12;transform:translate(0,0)}36%{opacity:1;transform:translate(-9px,-14px)}76%{opacity:.35;transform:translate(5px,-24px)}100%{opacity:.88;transform:translate(13px,-12px)}}"
    ]
    # Each active week springs up after the runner arrives. A butterfly emerges
    # from weeks that reach 12 contributions.
    meadow = box(0, 220, 1260, 6, "#174338")
    plant.update({"g": "#fc899f", "y": "#fbcc5e", "a": "#ee485a", "l": "#9de176", "v": "#ffb291"})
    daisy = draw(
        """
...ww
..wyyw
..wyyw
...ww
....s
.ll.s
..lss..l
....ssl
....s
.l..s
..ssd
....d
""",
        plant,
    )
    tulip = draw(
        """
..p..p
..pvvp
..agpa
...aa
....l
....s..l
..l.s.ls
..lslss
...ss
....s
....d
""",
        plant,
    )
    butter = []
    for wing in (
        """yy.....y
ywy...yy
.yp.w.py
..pp.pp
..ypppy
.yp...py""",
        """.yy..yy
.ywy.yy
..ywyp
...ppp
..yp.py
..p..p""",
        """...y
...wy
...yp
...pp
...py
...p""",
        """.yy..yy
.ywy.yy
..ywyp
...ppp
..yp.py
..p..p""",
    ):
        butter.append(draw(wing, plant, 2.7))
    defs += defn("flutter", seq("wings", butter, 0.43))
    defs += defn("gem", gem)
    for i in range(0, 1260, 9):
        s = rng.choice([0.65, 0.85, 0.95, 1.1, 1.35])
        meadow += at(i, 226 - 6 * s, bush, s)
    for i, week in enumerate(weeks):
        x = X(i)
        n = sum(v for _, v in week)
        t = pct(x)
        if not n:
            continue
        size = 1.6 + log1p(n) * 0.52
        code = at(-8, -17, bush, 2.75)
        if n > 2:
            flower = tulip if i % 4 == 2 else daisy
            high = 11 if i % 4 == 2 else 12
            code += at(
                -4.1 * size,
                -size * high,
                flower.replace("#fff4da", ("#fff8d7", "#ffdf85", "#ff8da5", "#aabbff")[i % 4]),
                size,
            )
        if n > 25:
            code += at(-15, -17, fungi, 2.45)
        loop(
            f"sprout{i}",
            [
                (0, "transform:scaleY(.16)"),
                (t, "transform:scaleY(.16)"),
                (t + 3, "transform:scaleY(1.1)"),
                (t + 4.6, "transform:scaleY(1)"),
                (96, "transform:scaleY(1)"),
                (100, "transform:scaleY(.16)"),
            ],
            "ease-in-out",
        )
        meadow += at(x, 226, animated(f"sprout{i}", code))
        if n >= 12:
            direction = 1 if i % 2 else -1
            dx = direction * (38 + i % 4 * 10)
            dy = -(85 + i % 6 * 11)
            loop(
                f"fly{i}",
                [
                    (0, opa(0)),
                    (t + 1.5, opa(0) + ";" + mov(-5, -10)),
                    (t + 4, opa(1) + ";" + mov(dx * 0.22, -54)),
                    (t + 6.7, opa(1) + ";" + mov(dx * 0.8, dy + 13)),
                    (t + 8.5, opa(0.94) + ";" + mov(dx * 0.73, dy - 12)),
                    (min(t + 11, 99.9), opa(0) + ";" + mov(dx, dy - 30)),
                    (100, opa(0)),
                ],
            )
            meadow += at(x, ground, animated(f"fly{i}", use("flutter"), 'opacity="0"'))
    # An actual flight pose replaces the run cycle between takeoff and landing.
    leaping = at(
        -32,
        -86,
        at(0, 23, draw(legs[0], c))
        + at(1, 15, torso)
        + head
        + at(15, 10, group("rotate(-148 5 4)", hand)),
        3,
    )
    # Two-colour scarf, with a free end that curls as the runner changes direction.
    scarfs = []
    for wave in range(4):
        pixels = ""
        for k in range(15):
            yy = round(1.4 * math.sin((k + wave * 2.7) * 0.55) - k * 0.22)
            pixels += (
                box(-k, yy, 1, 3, "#ad3438") + box(-k, yy, 1, 2, "#fb5c39") + box(-k, yy, 1, 1, "#ffa64b")
            )
        scarfs.append(at(-14, -39, pixels, 3))
    scarf = seq("scarf", scarfs, 0.52)
    # Small non-merge hops over busy flower patches, with larger jumps for collections.
    hops = []
    for i, w in enumerate(weeks):
        if i in jumps or any(abs(i - j) < 4 for j in jumps):
            continue
        if sum(n for _, n in w) >= 14 and (not hops or i - hops[-1] >= 6):
            hops.append(i)
    arcs = sorted([(X(i), 42, 66) for i in jumps] + [(X(i), 47, 30) for i in hops])
    arcpath("leap", arcs)
    arcpath("hop", [(x, w * 0.7, h * 0.54) for x, w, h in arcs], 74)
    loop("journey", [(0, mov(start)), (100, mov(finish))])
    for kind in ("air", "onfoot"):
        off = int(kind == "onfoot")
        on = 1 - off
        poses = [(0, opa(off))]
        for cx, w, h in arcs:
            poses.extend(
                [
                    (pct(cx - w * 0.85), opa(off)),
                    (pct(cx - w * 0.85) + 0.01, opa(on)),
                    (pct(cx + w * 0.9), opa(on)),
                    (pct(cx + w * 0.9) + 0.01, opa(off)),
                ]
            )
        loop(kind, poses + [(100, opa(off))])
    # Trail disintegrates into small dust pixels near the ground.
    trail = ""
    for i in range(3):
        trail += animated(
            "dust",
            box(0, 0, 7, 6, "#ffe7b2") + box(-6, 4, 4, 4, "#eaa876"),
            f'opacity="0" style="animation-delay:-{i * 0.14}s"',
        )
    css += [
        ".dust{animation:dust .42s linear infinite}@keyframes dust{0%{opacity:0;transform:translate(-10px,-8px)}27%{opacity:.85;transform:translate(-24px,-10px)}100%{opacity:0;transform:translate(-53px,-29px)}}"
    ]
    sprinter = animated("onfoot", runner) + animated("air", leaping, 'opacity="0"') + scarf
    avatar = at(-74, ground, animated("hop", kitty)) + at(
        0, ground, animated("onfoot", trail) + animated("leap", sprinter)
    )
    actor = animated("journey", avatar, 'transform="translate(563)"')
    # Gold pickup effects are clustered; every individual merge date stays marked below.
    prizes = ""
    for j in jumps:
        t = pct(X(j))
        loop(
            f"take{j}",
            [
                (0, opa(1)),
                (t - 1.4, opa(1) + ";" + mov(0)),
                (t + 0.3, opa(0) + ";" + mov(0, -29)),
                (96, opa(0)),
                (100, opa(1)),
            ],
        )
        prizes += at(
            X(j),
            ground - 139,
            animated(
                f"take{j}",
                animated("coin", at(-12.5, -12.5, use("gem"), 5), f'style="animation-delay:-{j / 4}s"'),
            ),
        )
        for z in range(9):
            a = 2 * math.pi * z / 9
            u, v = round(math.cos(a) * 48), round(math.sin(a) * 39)
            cls = f"pop{j}p{z}"
            loop(
                cls,
                [
                    (0, opa(0)),
                    (t - 1, opa(0) + ";" + mov(0)),
                    (t, opa(1) + ";" + mov(u * 0.6, v * 0.6)),
                    (t + 1, opa(1) + ";" + mov(u, v)),
                    (t + 3.4, opa(0) + ";" + mov(u * 1.4, v * 1.2 + 47)),
                    (100, opa(0)),
                ],
            )
            prizes += at(
                X(j),
                ground - 138,
                animated(cls, box(-3, -3, 6, 6, ("#ffdb57", "#ffffce", "#ff9653")[z % 3]), 'opacity="0"'),
            )
    css += [
        ".coin{animation:flip 1.9s ease-in-out infinite}@keyframes flip{0%,54%,100%{transform:scaleX(1)}78%{transform:scaleX(.24)}}"
    ]
    # Live calendar layer. Color intensity is fixed to each day's count.
    cal = ""
    for i, week in enumerate(weeks):
        x = X(i)
        t = pct(x)
        overlay = ""
        for day, n in week:
            yi = (day.weekday() + 1) % 7
            y = ground + 22 * yi + 3
            fill = (
                "#1c2430"
                if not n
                else "#0e502e"
                if n < 3
                else "#087842"
                if n < 8
                else "#21a253"
                if n < 20
                else "#46d165"
            )
            cell = box(x - 9.5, y, 19, 19, fill, 3)
            if mcount[day]:
                cell += at(x - 6, y + 3.5, use("gem"), 2.4)
            cal += daily(day, n, cell)
            overlay += box(x - 9.5, y, 19, 19, "#c2ffa1" if n else "#425069", 3)
        loop(f"lit{i}", [(0, opa(0)), (t - 1, opa(0)), (t, opa(0.42)), (t + 5, opa(0)), (100, opa(0))])
        cal += animated(f"lit{i}", overlay, 'opacity="0"')
    for i, name in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
        cal += txt(58, ground + i * 22 + 19, name, 21, "#a4afbc", 500, "end")
    for m, items in months.items():
        # Avoid overlapping labels when the first month is only one or two columns.
        if len(items) < 9 or (items[0][0] == 0 and len(items) < 21):
            continue
        cal += txt(X((items[0][0] + pad) // 7) - 6, ground + 185, m.strftime("%b"), 23, "#b3bfcd", 500)
    cal += txt(x0, ground + 241, f"{total:,} contributions", 33, "#f2f6fa", 700)
    cal += txt(390, ground + 240, f"{active} active days", 28, "#a6b5c4", 500)
    cal += at(920, ground + 219, use("gem"), 4.8) + txt(
        957, ground + 240, "External PR merged", 27, "#e4e9ef", 500
    )
    art = (
        f"<defs>{defs}</defs>"
        + box(0, 0, width, height, "#0d1117")
        + '<g clip-path="url(#strip)" shape-rendering="crispEdges">'
        + scene
        + meadow
        + actor
        + prizes
        + "</g>"
        + cal
    )
    description = f"{total:,} contributions over {active} active days. {dates}. Weekly contributions grow flowers. Gold diamonds mark external PR merge days."
    style = "@media (prefers-reduced-motion:no-preference){" + "".join(css) + "}"
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}"><title>Contribution garden · Day to night</title><desc>{description}</desc><style>{style}</style>{art}</svg>'
