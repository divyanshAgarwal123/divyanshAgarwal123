"""The recent cover skyline and weekly calendar layout."""
from datetime import date
from math import log1p
from random import Random

INK, GOLD, CORAL, MINT = '#121c30', '#ffdc65', '#ff5364', '#59efca'
SPAN = 35


def elevation(count):
    # Leave headroom for unusually busy days without shrinking earlier towers.
    if count > 100:
        return 0.91 + 0.09 * (count - 100) / (count - 50)
    return 0.91 * log1p(count) / log1p(100)


def buildings(days, merges):
    recent = days[-SPAN:]
    towers = []
    for i, (day, count) in enumerate(recent):
        # Keep the scale stable as new days enter. A logarithmic scale lets
        # one contribution show up even alongside a hundred-contribution day.
        height = 7 + 85 * elevation(count)
        towers.append(dict(date=day, count=count, merges=merges[day], x=486 + i*14.17,
                           h=round(height, 6), w=13.2))
    return towers


def front(towers):
    total = sum(t['count'] for t in towers)
    latest = towers[-1]['count']
    def figure(x, value, width):
        size = min(width, 39*len(str(value)))
        return f'<text x="{x}" y="80" textLength="{size}" lengthAdjust="spacingAndGlyphs">{value}</text>'
    parts = [f'''<g fill="{INK}" text-anchor="middle" font-family="Arial,Helvetica,sans-serif" font-weight="900">
    <text x="656" y="25" font-size="19" letter-spacing="2.8">CONTRIBUTIONS</text>
    <g font-family="Impact,Arial Black,Arial,sans-serif" font-size="57" transform="skewX(-4)">
      {figure(586,total,133)}{figure(736,latest,104)}
    </g>
    <path stroke="{INK}" stroke-width="3" d="M668 35L659 86"/>
    <g font-size="19" letter-spacing="1">
      <text x="581" y="102">LAST {SPAN} DAYS</text><text x="731" y="102">TODAY</text>
    </g></g>''']
    for i,t in enumerate(towers):
        day, n, merges = t['date'], t['count'], t['merges']
        h, x, w = t['h'], t['x'], t['w']
        rng = Random(day)
        now = i == len(towers)-1
        kind = 'today' if now else 'day'
        parts.append(f'''<g transform="translate({x:.2f} 207)" id="day-{day}" data-count="{n}" data-merges="{merges}">
          <title>{day} · {n} contributions · {merges} external PRs merged</title>
          <g class="{kind}">
          <rect y="-{h}" width="{w}" height="{h+1}" fill="{INK}"/>
          <path fill="{'#107a79' if now else '#263a58'}" d="M0 0v-{h}h3V0Z"/>''')
        if n:
            ledge = rng.choice((0,2,3))
            parts.append(f'<path fill="{INK}" d="M2 -{h-1}v-{ledge+1}h9v{ledge+1}Z"/>')
            # Windows are architectural texture. Height alone encodes daily activity.
            columns = rng.choice((2, 3))
            paths = [[],[]]
            for floor in range(int((h-4)//6)):
                for j in range(columns):
                    xx = 2.3 + j*(10/columns)
                    path = f'M{xx:.2f} -{6+floor*6}h{10/columns-1.7:.2f}v3h-{10/columns-1.7:.2f}Z'
                    paths[0 if rng.random()<.60 or floor==0 else 1].append(path)
            for light, windows in zip((MINT if now else GOLD, '#42546d'), paths):
                if windows:
                    parts.append(f'<path fill="{light}" d="{"".join(windows)}"/>')
        if merges:
            parts.append(f'''<path d="M6.6 -{h}v-7" stroke="{INK}" stroke-width="1.6"/>
            <circle class="beacon" cx="6.6" cy="-{h+7}" r="3.3" fill="{CORAL}" stroke="{INK}" stroke-width="1.3"/>''')
        if now:
            parts.append(f'<path d="M0 -{h}h{w}" stroke="{MINT}" stroke-width="2.6"/>')
        parts.append('</g></g>')
    return ''.join(parts)


def weeks(days):
    # Pad the first partial week, if any. Sunday is the first row of the garden.
    aligned = [None] * ((date.fromisoformat(days[0][0]).weekday()+1)%7) + list(days)
    return [aligned[i:i+7] for i in range(0,len(aligned),7)]
