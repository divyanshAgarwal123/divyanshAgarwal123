"""Build a contribution-driven comic strip from verified public records."""
from collections import defaultdict
from datetime import date
from pathlib import Path
from hashlib import sha256
import csv, random, re, html, json, subprocess
from motion import stage,panel,chapter
root=Path(__file__).resolve().parent.parent
out=root/'assets'
out.mkdir(exist_ok=True)
with (root/'source'/'merges.tsv').open() as f: data=list(csv.DictReader(f,delimiter='\t'))
url_re=re.compile(r'https://github.com/([^/]+/[^/]+)/pull/(\d+)')
urls=[row['url'] for row in data]
assert len(set(urls))==len(data)
repos=defaultdict(list)
for row in data:
    repo,n=url_re.fullmatch(row['url']).groups()
    assert not repo.lower().startswith('divyanshagarwal123/')
    assert date(2021,1,1)<=date.fromisoformat(row['merged_utc'][:10])
    repos[repo].append((n,row['url']))
log=json.loads((root/'source/commits.json').read_text())
towers,scale=stage(repos)
buildings=[b['repo'] for b in towers]
for b in towers:
    pool=list(range(b['rows']*b['cols']))
    random.Random(b['repo']).shuffle(pool)
    b['cells']=dict(zip(pool,b['pr']))
    b.update(x=483+b['x']*scale*1.8,w=b['w']*scale*1.8,y=round(207-b['h']*1.65,2),h=round(b['h']*1.65,2))
last=data[-1]['url']
subprocess.run(['node',str(root/'source/cover.cjs')],input=panel(towers,log,last),text=True,encoding='utf-8',check=True)
# Version the image link only when the artwork changes, so cached previews
# of an earlier commit cannot keep showing the previous bubble.
rev=sha256((out/'cover.svg').read_bytes()).hexdigest()[:12]
for i,name in enumerate(['mute','railgate','claimtrail']):
    (out/(name+'.svg')).write_text(chapter(name,name.upper(),i))
meta={'towers':[{q:b[q] for q in ('repo','pr','x','w','y','h')} for b in towers],
      'commits':log,'last':last,'total':len(data)}
(out/'scene.json').write_text(json.dumps(meta,ensure_ascii=False,separators=(',',':'))+'\n')
def commit_link(c):
    return 'https://github.com/'+c['repo']+'/commit/'+c['sha']
def literal(text):
    return html.escape(text).replace('[','&#91;').replace(']','&#93;').replace('@','&#64;').replace('*','&#42;').replace('`','&#96;').replace('_','&#95;')
lines=['# Public commit log','',
       'The speech bubble cycles through my three latest public commits indexed by GitHub, excluding the profile repository. Select a hash to read the change.','']
for entry in log:
    lines+=['- [`'+entry['sha'][:7]+'`]('+commit_link(entry)+') · **'+literal(entry['repo'])+'** · '+literal(entry['subject'])]
lines+=['','[Back to the profile](README.md)','']
(root/'COMMITS.md').write_text('\n'.join(lines))
lines=['# The Pune skyline','',
       f'{len(buildings)} buildings represent public repositories outside my account. Each of the {len(data)} lit windows marks a merged pull request. The pink one marks [the latest merge]({last}).','',
       '![Recent commits alongside the skyline](assets/cover.svg)','',
       'Read the buildings from left to right. Each list runs from earliest merge to latest. [GitHub Actions](.github/workflows/pune-skyline.yml) checks for public activity twice an hour.','',
       '[Public commits](COMMITS.md) · [Source data](source/merges.tsv) · [Profile](README.md)','']
for k,b in enumerate(towers):
    name=b['repo'];prs=b['pr']
    lines += [f'### {k+1} · [{name}](https://github.com/{name})','',str(len(prs))+(' merge' if len(prs)==1 else ' merges')+' · '+' · '.join(f'[#{n}](https://github.com/{name}/pull/{n})' for n in prs),'']
(root/'SKYLINE.md').write_text('\n'.join(lines))
caption=f'<sub><a href="SKYLINE.md">{len(data)} merged PRs across {len(buildings)} external repositories</a> · One window per merge · <a href="COMMITS.md">{len(log)} recent commits</a></sub>'
md=(root/'README.md').read_text()
block=f'''<!-- ACTIVITY -->
<a href="COMMITS.md"><img src="assets/cover.svg?v={rev}" width="100%" alt="Divyansh Agarwal. Latest public commits and a skyline of {len(buildings)} repositories with {len(data)} merged pull requests."></a>

{caption}
<!-- END -->'''
assert md.count('<!-- ACTIVITY -->')==md.count('<!-- END -->')==1
(root/'README.md').write_text(md.split('<!-- ACTIVITY -->')[0]+block+md.split('<!-- END -->')[1])
