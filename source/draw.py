"""Build a contribution-driven comic strip from verified public records."""
from collections import defaultdict, Counter
from datetime import date
from pathlib import Path
from hashlib import sha256
import csv, re, html, json, subprocess
from motion import panel,chapter
from days import read_days
from skyline import buildings,panorama,weeks,SPAN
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
days=read_days(root/'source/days.tsv')
merges=Counter(r['merged_utc'][:10] for r in data)
towers=buildings(days,merges)
year=sum(n for _,n in days)
(out/'year.svg').write_text(panorama(days,merges))
yearrev=sha256((out/'year.svg').read_bytes()).hexdigest()[:12]
last=data[-1]['url']
subprocess.run(['node',str(root/'source/cover.cjs')],input=panel(towers,log),text=True,encoding='utf-8',check=True)
# Version the image link only when the artwork changes, so cached previews
# of an earlier commit cannot keep showing the previous bubble.
rev=sha256((out/'cover.svg').read_bytes()).hexdigest()[:12]
for i,name in enumerate(['mute','railgate','claimtrail']):
    (out/(name+'.svg')).write_text(chapter(name,name.upper(),i))
meta={'towers':towers, 'contributions':year,'merges':len(data),
      'commits':log,'last':last,'repositories':len(repos)}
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
       f'![GitHub contribution calendar in the shape of a city. {year:,} contributions.](assets/year.svg?v={yearrev})','',
       'Each week runs from Sunday at the back to Saturday at the front. Read the weeks from left to right. A flat tile means zero contributions. Taller buildings mean busier days. Pink beacons mark days when at least one of my pull requests merged in an external repository.','',
       f'The [profile cover](README.md) zooms in on the latest {SPAN} days, with today on the right in mint. Both views use the daily counts on [my public GitHub calendar](https://github.com/divyanshAgarwal123). Heights use a logarithmic scale so quiet days stay visible. Merge dates use UTC and add no extra points.','',
       '[Calendar data](source/days.tsv) · [Recent commits](COMMITS.md) · [Refresh workflow](.github/workflows/pune-skyline.yml)','',
       '<details><summary>Daily contribution counts</summary>','',
       '| Week starting | Sun | Mon | Tue | Wed | Thu | Fri | Sat |',
       '| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
for week in weeks(days):
    key=next(day[0] for day in week if day)
    cells=[str(day[1]) if day else '' for day in week]+['']*(7-len(week))
    lines.append('| '+key+' | '+' | '.join(cells)+' |')
lines+=['','</details>','',
        '## External pull requests','',
        f'{len(data)} merges across {len(repos)} public repositories. [Latest merge]({last}) · [Merge dates](source/merges.tsv)','']
for name,items in sorted(repos.items(),key=lambda entry:(-len(entry[1]),entry[0])):
    lines += [f'### [{name}](https://github.com/{name})','',str(len(items))+(' merge' if len(items)==1 else ' merges')+' · '+' · '.join(f'[#{n}]({url})' for n,url in items),'']
(root/'SKYLINE.md').write_text('\n'.join(lines))
caption=f'<sub>One building per day · Pink lights mark merges · <a href="SKYLINE.md">Daily counts</a> · <a href="SKYLINE.md#external-pull-requests">{len(data)} merged PRs across {len(repos)} repos</a> · <a href="COMMITS.md">Commit log</a></sub>'
md=(root/'README.md').read_text()
block=f'''<!-- ACTIVITY -->
<a href="COMMITS.md"><img src="assets/cover.svg?v={rev}" width="100%" alt="Divyansh Agarwal. Latest public commits and a Pune skyline of the last {SPAN} days. {sum(n for _,n in days[-SPAN:])} contributions, {days[-1][1]} today. Each tower represents a day."></a>

{caption}
<!-- END -->'''
assert md.count('<!-- ACTIVITY -->')==md.count('<!-- END -->')==1
assert md.count('<!-- YEAR -->')==md.count('<!-- YEAR END -->')==1
year_block=f'''<!-- YEAR -->
<a href="SKYLINE.md"><img src="assets/year.svg?v={yearrev}" width="100%" alt="{year:,} contributions in the last year. One building per day, weeks from left to right. Open the daily counts."></a>
<!-- YEAR END -->'''
md=md.split('<!-- YEAR -->')[0]+year_block+md.split('<!-- YEAR END -->')[1]
(root/'README.md').write_text(md.split('<!-- ACTIVITY -->')[0]+block+md.split('<!-- END -->')[1])
