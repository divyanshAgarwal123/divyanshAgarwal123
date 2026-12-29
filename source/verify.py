"""Check the comic, its motion layers and its text equivalents without network access."""
import json,csv,re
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
expected={f'pr-{k+1}-{n}':f'https://github.com/{t["repo"]}/pull/{n}' for k,t in enumerate(scene['towers']) for n in t['pr']}
assert set(expected.values())==set(prs) and scene['total']==len(prs)==len(set(prs))
assert scene['last']==prs[-1] and scene['commits']==log
assert all(url in sky for url in prs)
assert all(c['repo']+'/commit/'+c['sha'] in read('COMMITS.md') for c in log)
# The PR diagram stays untouched during automated refreshes.
fixed=['prometheus'] if (root/'assets/prometheus.svg').exists() else []
for file in ['cover','railgate','claimtrail','mute']+fixed:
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
    if file!='cover':continue
    rects=[r for r in frame.iter() if r.get('id','').startswith('pr-')]
    assert {r.get('id') for r in rects}==set(expected) and len(rects)==len(prs)
    assert [expected[r.get('id')] for r in rects if r.get('class')=='latestlight']==[prs[-1]]
    assert all(469<float(r.get('x'))<999 and 107<float(r.get('y'))<207 for r in rects)
    assert [r.get('id') for r in frame.iter() if r.get('class','').startswith('edition ')]==['commit-'+c['sha'] for c in log[:3]]
md=read('README.md')
assert f"{len(prs)} merged PRs across {len(scene['towers'])} external repositories" in md
assert all('assets/'+f in md for f in ['prometheus.svg','cover.svg','mute.svg','railgate.svg','claimtrail.svg'])
print(f"Checked {len(prs)} windows, {len(scene['towers'])} buildings and {len(log)} commits.")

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
