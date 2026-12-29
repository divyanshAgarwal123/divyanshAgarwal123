"""Check the comic, its motion layers and its text equivalents without network access."""
import json,csv
from collections import Counter
from datetime import date
from days import read_days
from skyline import SPAN
from pathlib import Path
from hashlib import sha256
from xml.etree import ElementTree as ET
root=Path(__file__).resolve().parents[1]
def read(name):return (root/name).read_text()
scene=json.loads(read('assets/scene.json'))
rows=list(csv.DictReader(read('source/merges.tsv').splitlines(),delimiter='\t'))
prs=[r['url'] for r in rows]
sky=read('SKYLINE.md')
log=json.loads(read('source/commits.json'))
days=read_days(root/'source/days.tsv')
merges=Counter(row['merged_utc'][:10] for row in rows)
repos={url.split('/pull/')[0] for url in prs}
assert scene['merges']==len(prs)==len(set(prs))
assert scene['repositories']==len(repos)
assert scene['contributions']==sum(n for _,n in days)
assert [(t['date'],t['count'],t['merges']) for t in scene['towers']]==[(d,n,merges[d]) for d,n in days[-SPAN:]]
assert all(0<t['h']<=92 and 480<t['x']<980 for t in scene['towers'])
assert scene['last']==prs[-1] and scene['commits']==log
assert all(url in sky for url in prs)
assert all(c['repo']+'/commit/'+c['sha'] in read('COMMITS.md') for c in log)
# The PR diagram stays untouched during automated refreshes.
fixed=['prometheus'] if (root/'assets/prometheus.svg').exists() else []
for file in ['cover','garden','railgate','claimtrail','mute']+fixed:
    source=read('assets/'+file+'.svg')
    frame=ET.fromstring(source)
    assert 'prefers-reduced-motion:no-preference' in source and '@keyframes' in source
    # External URLs can appear as escaped commit text. Only elements and
    # resource attributes can load content.
    for node in frame.iter():
        assert node.tag.split('}')[-1] not in ('script','foreignObject','a','iframe')
        for key,val in node.attrib.items():
            attr=key.split('}')[-1]
            assert not attr.lower().startswith('on')
            if attr=='href':
                assert val.startswith('#') or (file=='cover' and val.startswith('data:image/png;base64,'))
    if file=='garden':
        assert frame.get('viewBox')=='0 0 1260 488'
        assert all('animation:'+motion in source for motion in ['journey','hop','leap','warm','daylight','moon','scamper','pace'])
        assert all('style' not in el.attrib for el in frame.iter() if el.get('class','').startswith('take'))
        ids={el.get('id') for el in frame.iter() if el.get('id')}
        assert all(el.get('href')[1:] in ids for el in frame.iter() if el.get('href'))
        cells=[el for el in frame.iter() if el.get('data-date')]
        assert [(el.get('data-date'),int(el.get('data-count')),int(el.get('data-merges'))) for el in cells]==[(d,n,merges[d]) for d,n in days]
        for cell,(day,n) in zip(cells,days):
            assert len(cell.findall(".//*[@href='#gem']"))==int(merges[day]>0)
            square=cell.find('{*}rect')
            assert float(square.get('y'))==229+22*((date.fromisoformat(day).weekday()+1)%7)
            assert 0<float(square.get('x'))<1241
        assert f"{scene['contributions']:,} contributions" in source
        assert f"{sum(n>0 for _,n in days)} active days" in source
        for page in [sky,read('README.md')]:
            assert 'assets/garden.svg?v='+sha256(source.encode()).hexdigest()[:12] in page
            assert 'assets/year.svg' not in page
        continue
    if file!='cover':continue
    prefix='day-'
    plots=[r for r in frame.iter() if r.get('id','').startswith(prefix)]
    records=[(p.get('id')[len(prefix):],int(p.get('data-count')),int(p.get('data-merges'))) for p in plots]
    visible=days[-SPAN:]
    assert records==[(d,n,merges[d]) for d,n in visible]
    assert [p.get('id') for p in plots if p.find(".//*[@class='today']") is not None]==['day-'+days[-1][0]]
    for plot, (day,n),t in zip(plots,visible,scene['towers']):
        assert len(plot.findall(".//*[@class='beacon']"))==int(merges[day]>0)
        assert float(plot.find('.//{*}rect').get('height'))==t['h']+1
    assert [r.get('id') for r in frame.iter() if r.get('class','').startswith('edition ')]==['commit-'+c['sha'] for c in log[:3]]
md=read('README.md')
assert f"{len(prs)} merged PRs across {len(repos)} repos" in md
assert all('assets/'+f in md for f in ['prometheus.svg','cover.svg','mute.svg','railgate.svg','claimtrail.svg'])
print(f"Checked {len(days)} garden squares, {SPAN} cover buildings, {len(prs)} PRs and {len(log)} commits.")

if (root/'assets/cover.svg').is_file():
    import base64
    src=read('assets/cover.svg')
    cover=ET.fromstring(src)
    assert cover.get('viewBox')=='0 0 1200 700'
    assert 'prefers-reduced-motion:no-preference' in src
    assert 'cover.svg?v='+sha256(src.encode()).hexdigest()[:12] in md
    assert 'animation:inkBlink' in src and 'animation:passing' in src
    assert len(log)<2 or 'animation:logpage' in src
    ids={node.get('id') for node in cover.iter()}
    refs=[node.get('{http://www.w3.org/1999/xlink}href') for node in cover.iter() if node.tag.endswith('}use')]
    assert {'speech','skyline','expression'}<=ids and src.count('class="eyelids lid')==7
    assert len(refs)==5 and all(ref[0]=='#' and ref[1:] in ids for ref in refs)
    [png]=[node.get('{http://www.w3.org/1999/xlink}href') for node in cover.iter() if node.tag.endswith('}image')]
    assert png.startswith('data:image/png;base64,')
    assert base64.b64decode(png.split(',',1)[1],validate=True)==(root/'assets/portrait.png').read_bytes()
    print("Verified portrait and motion layers.")
