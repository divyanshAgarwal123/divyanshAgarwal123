"""Animation primitives for a self-contained SVG. No script, remote fonts or remote resources."""
from html import escape
from textwrap import wrap
from hashlib import sha256
import random

def stage(repos):
    # Use a stable placement key. Extra stories fill before the next column opens.
    def key(repo):return sha256(('pune-4'+repo.lower()).encode()).hexdigest()
    towers=[]
    for i,repo in enumerate(sorted(repos,key=key)):
        n=len(repos[repo])
        cols=max(1 if n<=3 else 2 if n<=10 else 3 if n<=20 else 4,(n+14)//15)
        rows=(n+cols-1)//cols
        rng=random.Random(key(repo))
        rows=min(16,((rows+3)//4)*4+rng.randint(0,2))
        h=rows*3+5+rng.randint(0,2)
        towers.append(dict(repo=repo,pr=[num for num,_ in repos[repo]],w=cols*3+2,h=h,y=144-h,cols=cols,rows=rows))
    width=sum(b['w']+1 for b in towers)
    scale=286/max(width,1)
    x=0
    for b in towers:
        b['x']=x
        x+=b['w']+1
    return towers,scale

INK='#121c30'
YELLOW='#ffdc65'
CYAN='#459cc3'
GREEN='#3ab6a7'
PAPER='#fffcef'
RED='#e75669'

def defs(key):
    return f'''<defs>
    <pattern id="{key}-dots" patternUnits="userSpaceOnUse" width="4" height="4" patternTransform="rotate(30)">
    <circle cx="2" cy="2" r="1.05" fill="{INK}"/></pattern>
    <pattern id="{key}-shade" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(33)">
    <path stroke="{INK}" stroke-width="1.6" d="M0 0V5"/></pattern>
    </defs>'''

def mast(x,y,size,ink=INK):
    return f'''<g transform="translate({x} {y}) scale({size})" fill="none" stroke="{ink}" stroke-width="2">
    <path d="M-12 0L-1-104H1L12 0M-9-2L8-18L-6-34L5-47L-4-58L3-69L-2-80L2-89
    M9-2L-8-18L6-34L-5-47L4-58L-3-69L2-80L-2-89M0-104V-126M-9-95H8M-7-88H8M-8-68H9"/>
    <path stroke-width="4" d="M-8-102V-86M8-96V-84M-8-77V-62M9-73V-64"/>
    <circle fill="{RED}" cy="-126" r="3"/></g>'''

def msg(row,i,count):
    short=row['repo'].split('/')[-1]
    if len(short)>23:short=short[:22]+'…'
    lines=wrap(row['subject'],28,break_on_hyphens=False) or ['(no subject)']
    if len(lines)>3: lines[2]=lines[2][:26].rstrip()+'…'
    shown=lines[:3]
    text=''
    # Keep the actual wording and preserve all letters on a three-line page.
    for j,line in enumerate(shown):
        width=sum(.32 if c in "iltfj .,:/-" else .96 if c in "WMwm@" or ord(c)>900 else .7 if c.isupper() else .57 for c in line)*34
        fit=' textLength="514" lengthAdjust="spacingAndGlyphs"' if width>514 else ''
        y=551+39*j-19.5*(len(shown)-1)
        text+=f'<tspan x="863" y="{y}"{fit}>{escape(line)}</tspan>'
    pages=''.join(f'<circle cx="{863+26*(k-(count-1)/2)}" cy="628" r="{8 if i==k else 6}" stroke="{INK}" stroke-width="2.7" fill="{RED if i==k else PAPER}"/>' for k in range(count))
    return f'''<g class="edition entry{i}" id="commit-{row['sha']}">
      <title>{escape(row['repo'])} · {escape(row['subject'])}</title>
      <text x="863" y="466" font-family="Menlo,Consolas,monospace" fill="{INK}" text-anchor="middle" font-size="23" font-weight="bold">
        <tspan fill="#a92948">{row['sha'][:7]}</tspan> {escape(short)}</text>
      <text font-family="Arial,Helvetica,sans-serif" font-weight="bold" font-size="34" letter-spacing="-.65" fill="{INK}" text-anchor="middle">{text}</text>
      {pages}</g>'''

def reel(n):
    keyframes=[]
    for i in range(n):
        keyframes.append(f'.entry{i}{{animation:logpage {7*n}s cubic-bezier(.4,0,.24,1) {-7*((n-i)%n)-0.52}s infinite}}')
    return f'''<style>
    .edition{{opacity:0}}.entry0{{opacity:1}}
    @media (prefers-reduced-motion:no-preference){{
    {''.join(keyframes) if n>1 else ''}
    @keyframes logpage{{0%,100%{{opacity:0;transform:translateY(4px)}}{7/n:.3f}%,{94/n:.3f}%{{opacity:1;transform:translateY(0)}}{100/n:.3f}%,99%{{opacity:0;transform:translateY(-4px)}}}}
    .train{{animation:passing 16s linear -6.4s infinite}}
    @keyframes passing{{from{{transform:translateX(-255px)}}82%,100%{{transform:translateX(580px)}}}}
    .latestlight{{animation:blinkWindow 3s ease-in-out infinite}}
    @keyframes blinkWindow{{0%,100%{{fill:{RED}}}50%{{fill:{PAPER}}}}}
    .birds{{animation:overpass 23s linear -10s infinite}}
    @keyframes overpass{{0%{{transform:translate(171px,18px)}}85%{{opacity:1}}100%{{transform:translate(-5px,-24px);opacity:0}}}}
    }}</style>'''

def city(towers,latest):
    rng=random.Random(46)
    sky='#91d6ef'
    out=[f'''<g clip-path="url(#cityFrame)"><path fill="{sky}" d="M438 0H1020V240H438Z"/>
    <path fill="#76c5e2" d="M930 134L495 50V19ZM930 134L620 -5H716ZM930 134L800 -5H838ZM930 134L968 -3H1013ZM930 134L475 122V157Z"/>
    <path fill="url(#pune-dots)" opacity=".07" d="M482 0H1000V170H482Z"/>
    <circle cx="953" cy="93" r="112" fill="{YELLOW}" stroke="{INK}" stroke-width="4"/><circle cx="953" cy="93" r="112" fill="url(#pune-dots)" opacity=".13"/>
    <path fill="{PAPER}" d="M779 99L902 88L877 95L956 91L880 99L909 98L799 110ZM956 52L1002 44V51Z"/>
    <path fill="url(#pune-shade)" opacity=".62" d="M469 119L524 108L563 125L617 119L641 131L671 119L729 144L814 120L852 127L910 98L925 99L1000 75V209H490Z"/>
    <path d="M477 139L525 121L552 131L582 132L596 128L615 137L643 138L662 143L683 129L732 151L789 135L802 136L831 128L844 129L884 104L901 100L908 104L928 94L952 101L989 89L1000 88V222H477Z" fill="url(#pune-dots)"/>
    <g class="birds" fill="{INK}"><path d="M834 37q7-2 12 2q6-7 13-6q-9 3-12 10q-6-5-13-6M865 45q6-2 9 1q5-5 10-4q-7 2-9 7q-4-3-10-4M846 61q6-2 9 0q4-5 10-4q-6 1-9 7Z"/></g>
    <g font-family="Impact,Arial Black,Arial,sans-serif" font-weight="900" fill="{INK}" font-size="77" letter-spacing="-3" transform="skewX(-4)">
    <text x="555" y="75" textLength="122" lengthAdjust="spacingAndGlyphs">{sum(len(t['pr']) for t in towers)}</text><text x="743" y="75" textLength="75" lengthAdjust="spacingAndGlyphs">{len(towers)}</text></g>
    <g font-family="Arial, sans-serif" font-size="19" fill="{INK}" font-weight="900" letter-spacing="1">
    <text x="543" y="102">MERGED PRs</text><text x="735" y="102">REPOS</text></g>
    <path stroke="{INK}" stroke-width="3.2" d="M709 18L690 103"/>
    {mast(941,160,1.04)}
    <path stroke="{INK}" fill="none" stroke-width="1.7" d="M937 75Q885 113 794 123M939 90Q812 146 759 132M943 56Q978 87 1017 78M942 65Q985 101 1010 92"/>''']
    for k,t in enumerate(towers):
        x,y,w,h=[t[a] for a in ('x','y','w','h')]
        out.append(f'<g id="building-{k}"><title>{escape(t["repo"])} · {len(t["pr"])} merged</title>')
        out.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h+2:.2f}" fill="{INK}"/>')
        out.append(f'<path fill="{INK}" d="M{x:.2f} {y}h{w:.2f}v-1.8h-{w*.2:.2f}v-{k%7}h-{w*.58:.2f}v{k%7}H{x:.2f}Z"/>')
        if k%3==0:
            out.append(f'<path stroke="{INK}" stroke-width="1.6" d="M{x+w*.45:.2f} {y}v-{rng.randint(7,18)}m-3 4h6"/>')
        col=w/(t['cols']*3+2)
        for i,num in t['cells'].items():
            xx=x+(2+3*(i%t['cols']))*col
            yy=y+5.7+3*(i//t['cols'])*1.65
            hot=latest==f"https://github.com/{t['repo']}/pull/{num}"
            out.append(f'''<rect id="pr-{k+1}-{num}" x="{xx:.2f}" y="{yy:.2f}" width="{1.83*col:.2f}" height="3" fill="{RED if hot else YELLOW}" class="{'latestlight' if hot else 'pane'}"/>''')
        out.append('</g>')
    out.append(f'''<path fill="{INK}" d="M449 207H1020V240H449Z"/><path stroke="{PAPER}" stroke-width="2" d="M459 231H1000M600 236H931"/>
    <g transform="translate(465 210)">
    <g class="train" fill="{PAPER}">''')
    for i in range(3):
        out.append(f'<g transform="translate({i*77})"><path d="M0 0H69L76 {8 if i==2 else 2}V18H0Z"/><path stroke="{RED}" stroke-width="3" d="M0 14H76"/><path fill="{INK}" d="M2 4H13V10H2ZM16 3h7v14h-7ZM26 4h11v6H26ZM39 4h11v6H39ZM53 3h7v14h-7ZM63 4h6l4 6H63Z"/></g>')
    out.append('</g></g></g>')
    return ''.join(out)

def panel(towers,log,latest):
    count=min(len(log),3)
    # The point stops just beside the mouth. The wider lower arc leaves
    # space for three lines without crossing the city or the name burst.
    speech=('M813 395 Q795 314 881 258 Q843 338 922 395 '
            'C1104 395 1174 432 1174 527 C1174 630 1092 676 873 676 '
            'C656 676 551 648 551 533 C551 439 632 398 813 395Z')
    return f'''{defs("pune")}{reel(count)}
    <defs><clipPath id="cityFrame"><path d="M477 0H969L1013 240H477Z"/></clipPath>
      <pattern id="emeraldDots" width="9" height="9" patternTransform="rotate(35)" patternUnits="userSpaceOnUse"><circle cx="4.5" cy="4.5" r="2.45" fill="#006969"/></pattern>
    </defs>
    <path fill="{PAPER}" d="M0 410H1200V700H0Z"/>
    <path fill="{GREEN}" d="M0 420H1200V700H0Z"/>
    <path fill="url(#emeraldDots)" opacity=".33" d="M0 420H1200V700H0Z"/>
    <path d="M567 684L675 638L577 669M1200 671L1137 633L1200 656" fill="{INK}"/>
    <g id="skyline" transform="translate(-491 420) scale(1.03 1.1666667)">
        {city(towers,latest)}
    </g>
    <path d="M506 420L552 700" stroke="{INK}" stroke-width="19"/>
    <path d="M506 420L552 700" stroke="{PAPER}" stroke-width="10"/>
    <path fill="none" stroke="{INK}" stroke-width="10" d="M0 420H1200V700H0Z"/>
    <g id="speech">
      <path d="{speech}" transform="translate(2 5)" fill="{INK}" stroke="{INK}" stroke-width="7" stroke-linejoin="round"/>
      <path d="{speech}" fill="{PAPER}" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>
      <g transform="translate(573 384) rotate(-2)">
        <path d="M0 0H261L247 50H-12Z" transform="translate(2 3)" fill="{INK}" stroke="{INK}" stroke-width="5"/>
        <path d="M0 0H261L247 50H-12Z" fill="{YELLOW}" stroke="{INK}" stroke-width="5"/>
        <g stroke="{INK}" stroke-width="4" fill="{YELLOW}"><path d="M9 25H49"/><circle cx="29" cy="25" r="9"/></g>
        <text x="62" y="36" fill="{INK}" font-family="Impact,Arial Black,Arial,sans-serif" font-weight="900" font-size="29" letter-spacing=".4" transform="skewX(-8)" textLength="178" lengthAdjust="spacingAndGlyphs">LATEST COMMITS</text>
      </g>
      {''.join(msg(c,i,count) for i,c in enumerate(log[:count]))}
    </g>'''

def chapter(name, title, i):
    """Three separate illustrations so each cover can link directly to its repository."""
    sky=[CYAN,RED,GREEN][i]
    spot=[YELLOW,YELLOW,CYAN][i]
    x=[254,234,246][i]
    art=[]
    if i==0:
        art=[mast(226,141,.91),mast(289,142,.61),
             f'''<g fill="none" stroke="{INK}" stroke-width="3.2">
             <g class="transmission"><path d="M214 17q-11 10 0 20M238 17q11 10 0 20"/>
             <path d="M208 10q-19 16 0 33M244 10q19 16 0 33"/></g>
             <path stroke-width="1.8" d="M226 74Q265 112 289 83M226 80Q255 110 289 92M226 58L182 145M232 78L267 139"/></g>
             <path fill="url(#mute-shade)" d="M138 146l32-29 18-3 23-15 26 12 57-15 32 3v50Z"/>
             <path d="M81 160l61-25 36-4 34-17 19 3 18 8 23-7 28-3 25-15v60Z" fill="{INK}"/>''']
        anim='.transmission{animation:transmit 4.6s ease-in-out infinite}@keyframes transmit{0%,100%{opacity:.15}40%,65%{opacity:1}}'
    elif i==1:
        art=[f'''<g stroke="{INK}" fill="{INK}">
        <path d="M112 161L275 98L176 161M206 160L277 98L230 161"/>
        <path stroke-width="5" d="M294 16V140M282 45H324M274 101Q275 84 320 79" fill="none"/>
        <path stroke-width="1" d="M177 30Q270 68 294 21M275 47Q299 62 329 36" fill="none"/>
        <path d="M252 160V93H277V160"/><path fill="{PAPER}" d="M255 160v-46h4v46"/>
        <rect x="255" y="51" width="19" height="53" rx="9"/>
        <circle class="brake" fill="{RED}" cx="264" cy="63" r="6"/>
        <circle fill="#272544" cx="264" cy="78" r="6"/>
        <g transform="translate(260 105)"><g class="crossing"><path d="M0 -7H-119L-119 3H0Z" stroke-width="4" fill="{PAPER}"/>
        <path fill="{INK}" d="M0 -6l-7 8h-13l7-8Zm-28 0l-7 8h-13l7-8Zm-28 0l-7 8h-13l7-8Zm-28 0l-7 8h-13l7-8Z"/></g></g>
        <circle cx="264" cy="103" r="9" fill="{PAPER}" stroke-width="4"/>
        </g>''']
        anim='.crossing{animation:gate 11s ease-in-out infinite}@keyframes gate{0%,23%,82%,100%{transform:rotate(0deg)}42%,65%{transform:rotate(46deg)}}.brake{animation:signal 11s ease infinite}@keyframes signal{0%,23%,82%,100%{fill:#ff1552}42%,65%{fill:#272544}}'
    else:
        art=[f'''<g transform="rotate(12 250 90)">
        <path d="M189 43H293V166H189Z" fill="url(#claimtrail-shade)" stroke="{INK}" stroke-width="4"/>
        <path d="M198 31H302V166H198Z" fill="{PAPER}" stroke="{INK}" stroke-width="4"/>
        <path d="M205 42H244M205 50H225" stroke="{INK}" stroke-width="4"/>
        <path d="M210 70H274M210 79H288M210 88H288M210 97H277M210 106H271M210 115H289M210 124H288M210 133H268M210 142H281" stroke="{INK}" stroke-width="2.5"/>
        <path class="reviewline" stroke="{RED}" stroke-width="5" d="M207 73H285"/></g>
        <g class="lens"><path d="M266 121L303 162" stroke="{INK}" stroke-width="17"/><path d="M267 119L304 159" stroke="{PAPER}" stroke-width="2"/>
        <circle cx="244" cy="98" r="34" fill="none" stroke="{INK}" stroke-width="9"/><path d="M218 98q1-22 25-26" stroke="{PAPER}" stroke-width="4" fill="none"/></g>''']
        anim='.lens{animation:inspect 10s ease-in-out infinite}.reviewline{animation:trace 10s ease-in-out infinite}@keyframes inspect{0%,12%,95%,100%{transform:translate(-8px,-18px)}48%,65%{transform:translate(12px,7px)}}@keyframes trace{0%,12%,95%,100%{transform:translateY(0)}48%,65%{transform:translateY(27px)}}'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="320" height="160" viewBox="0 0 320 160">
    <title>{title}</title>{defs(name)}
    <style>@media (prefers-reduced-motion:no-preference){{{anim}}}</style>
    <rect width="320" height="160" fill="{sky}"/>
    <path d="M0 5L215 70L0 28ZM0 62L246 78L0 115ZM0 153L243 95L44 160ZM64 0L238 82L125 0ZM155 160L228 92L201 160Z" fill="{INK}" opacity=".09"/>
    <rect width="320" height="160" fill="url(#{name}-dots)" opacity=".28"/>
    <circle cx="{x}" cy="92" r="78" fill="{spot}"/>
    <circle cx="{x}" cy="92" r="78" fill="url(#{name}-dots)" opacity=".15"/>
    {''.join(art)}
    <path d="M0 0H74L63 32H0Z" fill="{INK}"/>
    <text x="12" y="23" font-family="Menlo,monospace" letter-spacing="3" font-weight="bold" font-size="21" fill="{PAPER}">0{i+1}</text>
    <g transform="translate(12 97) rotate(-3) skewX(-7) scale(.82 1)" font-family="Impact,Arial Black,Arial,sans-serif" font-size="{[61,47,40][i]}" font-weight="900" letter-spacing="-.7" stroke-linejoin="round">
    <text y="5" textLength="{[157,190,213][i]}" lengthAdjust="spacingAndGlyphs" stroke="{INK}" stroke-width="7" fill="{INK}">{title}</text>
    <text textLength="{[157,190,213][i]}" lengthAdjust="spacingAndGlyphs" stroke="{INK}" stroke-width="6" fill="{INK}">{title}</text>
    <text textLength="{[157,190,213][i]}" lengthAdjust="spacingAndGlyphs" fill="{PAPER}">{title}</text></g>
    <rect x="1.5" y="1.5" width="317" height="157" stroke="{INK}" fill="none" stroke-width="3"/></svg>'''
