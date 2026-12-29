"""Two views of one calendar. Dates remain in the order shown on GitHub."""
from datetime import date
from math import log1p, ceil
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
    # Pad the first partial week, if any. Sunday sits at the back of the city.
    aligned = [None] * ((date.fromisoformat(days[0][0]).weekday()+1)%7) + list(days)
    return [aligned[i:i+7] for i in range(0,len(aligned),7)]


def panorama(days, merges):
    calendar = weeks(days)
    total = sum(n for _,n in days)
    active = sum(n>0 for _,n in days)
    def stamp(iso):return date.fromisoformat(iso).strftime('%d %b %Y')
    result = [f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1440 520" width="1440" height="520">
    <title>{total:,} contributions over {active} active days in Pune</title>
    <desc>Each column runs from Sunday in the back to Saturday in the front. Higher buildings show busier days. Pink lights mark merged pull requests.</desc>
    <style>@media (prefers-reduced-motion:no-preference){{
      .spark{{animation:signal 3.8s ease-in-out infinite}}
      @keyframes signal{{0%,100%{{fill:{CORAL}}}50%{{fill:#ffb28c}}}}
    }}</style>
    <path fill="{INK}" d="M0 0H1440V520H0Z"/>
    <circle cx="1139" cy="215" r="134" fill="#244566"/>
    <path transform="translate(0 50)" fill="#1c3351" d="M0 195L88 181L149 204L276 148L319 175L384 159L466 196L545 161L590 172L664 135L743 178L821 174L901 139L1010 169L1096 132L1197 180L1320 157L1440 196V377H0Z"/>
    <path transform="translate(0 50)" fill="#182942" d="M0 208L122 231L168 206L243 224L382 182L510 211L563 199L696 232L865 192L927 203L1015 196L1129 221L1211 204L1333 179L1440 229V395H0Z"/>
    <g font-family="Arial,Helvetica,sans-serif" fill="#fffae8">
      <text x="52" y="84" font-weight="900" font-size="62" letter-spacing="-2">{total:,} contributions</text>
      <text x="55" y="124" font-size="26" fill="#a4c8df">{active} active days   ·   {stamp(days[0][0])} – {stamp(days[-1][0])}</text>
      <circle cx="1157" cy="62" r="6.5" fill="{CORAL}"/><text x="1175" y="69" font-size="24" font-weight="bold">External PR merged</text>
    </g>''']
    def tile(x,y):
        return f'M{x:.2f} {y}h21l-8 13h-21Z'
    dx = 1272 / len(calendar)
    # The front row occludes the back naturally. Draw each day as a single
    # piece, so the painted roof and all window bands use the same height.
    months = []
    for j in range(7):
        for i, week in enumerate(calendar):
            if j>=len(week) or not week[j]:continue
            day, n = week[j]
            x, y = 123+dx*i-10*j, 319+16*j
            h = round(169*elevation(n),2)
            if day.endswith('-01') and i < len(calendar)-1:
                months.append((i, date.fromisoformat(day).strftime('%b')))
            result.append(f'<g id="plot-{day}" data-count="{n}" data-merges="{merges[day]}"><title>{day} · {n} contributions</title>')
            if not n:
                result.append(f'<path d="{tile(x,y)}" fill="#304862"/>')
            else:
                top, face, side = (GOLD,'#a16939','#69482f') if n>=20 else ('#8af5dc','#187f81','#155563') if n>=5 else ('#96cfee','#3379a2','#225374')
                result.append(f'''<g stroke="{INK}" stroke-width="1.25" stroke-linejoin="round">
                <path fill="{face}" d="M{x-8:.2f} {y+13}h21v-{h}h-21Z"/>
                <path fill="{side}" d="M{x+13:.2f} {y+13}l8 -13v-{h}l-8 13Z"/>
                <path fill="{top}" d="{tile(x,y-h)}"/></g>''')
                lines = ''.join(f'M{x-5:.2f} {y+13-z}h15' for z in range(6,ceil(h)-3,7))
                if lines:
                    result.append(f'<path d="{lines}" stroke="{top}" stroke-width="2.7" stroke-dasharray="3 3"/>')
            if merges[day]:
                result.append(f'<path stroke="#ff9a91" stroke-width="1.6" d="M{x+6:.2f} {y-h+6}v-12"/><circle class="spark" cx="{x+6:.2f}" cy="{y-h-6}" r="4.1" fill="{CORAL}" stroke="{INK}" stroke-width="1.5"/>')
            result.append('</g>')
    result.append('<g font-family="Arial,Helvetica,sans-serif" font-size="24" fill="#b8daef">')
    for i,month in sorted(months):
        x = 55+dx*i
        result.append(f'<path stroke="#76a6c6" stroke-width="2" d="M{x:.2f} 441v9"/><text x="{x:.2f}" y="483">{month}</text>')
    result.append('</g></svg>')
    return '\n'.join(result)
