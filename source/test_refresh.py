"""Exercise the real refresh path offline in a temporary project. No remote writes."""
from pathlib import Path
from tempfile import TemporaryDirectory
import csv,json,shutil,sys
from unittest.mock import patch
from xml.etree import ElementTree
import sync
from datetime import date, timedelta
from days import read_days, PublicCalendar
from skyline import SPAN, elevation
src=Path(__file__).resolve().parents[1]
with TemporaryDirectory() as tmp:
    root=Path(tmp)
    shutil.copytree(src/'source',root/'source')
    shutil.copyfile(src/'README.md',root/'README.md')
    (root/'assets').mkdir()
    shutil.copyfile(src/'assets/portrait.png',root/'assets/portrait.png')
    rows=[(d['merged_utc'],d['url']) for d in csv.DictReader((root/'source/merges.tsv').open(),delimiter='\t')]
    logs=json.loads((root/'source/commits.json').read_text())
    daily=read_days(root/'source/days.tsv')
    def run(rows,log=logs,days=daily):
        with patch.object(sync,'ROOT',root), patch.object(sync,'public_days',return_value=days), patch.object(sync,'merged',return_value=rows),patch.object(sync,'commits',return_value=log):
            return sync.refresh()
    def scene():return json.loads((root/'assets/scene.json').read_text())
    def garden_cell(label):
        return ElementTree.parse(root/'assets/garden.svg').find(f".//*[@data-date='{label}']")
    def content():
        return {f.relative_to(root):f.read_bytes() for f in root.rglob('*') if f.is_file()}
    run(rows[:-1])
    before=scene()
    run(rows)
    after=scene()
    assert after['last']==rows[-1][1] and after['merges']==before['merges']+1
    assert after['contributions']==before['contributions']
    assert not run(rows)
    # A contribution by itself, without any new PR or public commit search result.
    label,n=daily[-1]
    taller=daily[:-1]+[(label,n+1)]
    changed=run(rows,days=taller)
    assert {'source/days.tsv','assets/cover.svg','assets/garden.svg','README.md','SKYLINE.md'}<=set(changed)
    assert int(garden_cell(label).get('data-count'))==n+1
    assert scene()['contributions']==after['contributions']+1
    assert scene()['towers'][-1]['h']>after['towers'][-1]['h']
    assert scene()['towers'][:-1]==after['towers'][:-1]
    assert all(elevation(n+1)>elevation(n) for n in range(1000))
    assert scene()['towers'][-1]['merges']==after['towers'][-1]['merges']
    assert not run(rows,days=taller)
    # Midnight moves the cover by one and gives a new day no lights.
    tomorrow=date.fromisoformat(label)+timedelta(days=1)
    newday=daily[1:]+[(tomorrow.isoformat(),0)]
    run(rows,days=newday)
    assert [b['date'] for b in scene()['towers']]==[day for day,_ in newday[-SPAN:]]
    assert scene()['towers'][-1]['count']==0
    assert garden_cell(daily[0][0]) is None
    assert garden_cell(tomorrow.isoformat()).get('data-count')=='0'
    # A merge on a zero-contribution day lights the beacon without adding height.
    before=scene()
    fresh=rows+[(tomorrow.isoformat()+'T01:02:03Z','https://github.com/zz-fixture/merge/pull/42')]
    run(fresh,days=newday)
    assert scene()['towers'][-1]['merges']==before['towers'][-1]['merges']+1
    assert scene()['towers'][-1]['h']==before['towers'][-1]['h']
    assert scene()['contributions']==before['contributions']
    assert scene()['repositories']==after['repositories']+1
    assert garden_cell(tomorrow.isoformat()).find(".//*[@href='#gem']") is not None
    # A backfilled contribution before the 35-day window only changes the garden.
    run(rows)
    past=[(daily[0][0],daily[0][1]+1),*daily[1:]]
    changed=run(rows,days=past)
    assert 'assets/garden.svg' in changed and 'assets/cover.svg' not in changed
    assert garden_cell(past[0][0]).get('data-count')==str(past[0][1])
    print('PASS: garden grows, rolls over, marks merge days and picks up historical corrections.')
    assert len(before['commits'])==len(after['commits'])
    print('PASS: daily growth, rollover, quiet day and external PR beacon without double counting.')
    samples=[dict(logs[0],repo='example-org/demo',subject='Check <color> & spacing',sha='0'*40),*logs[:-1]]
    run(rows,samples)
    assert scene()['commits'][0]!=after['commits'][0] and scene()['towers']==after['towers']
    assert 'Check &lt;color&gt; &amp;' in (root/'assets/cover.svg').read_text()
    # One or two available commits should leave a readable first frame.
    for n in [1,2]:
        run(rows,samples[:n])
        root_svg=ElementTree.parse(root/'assets/cover.svg')
        assert len([node for node in root_svg.iter() if 'edition ' in node.get('class','')])==n
    url_log=[dict(samples[0],subject='Update docs for https://example.org/<topic> & links')]
    run(rows,url_log)
    assert 'https://example.org/&lt;topic&gt;' in (root/'assets/cover.svg').read_text()
    stress=[dict(samples[0],subject='M'*170,repo='example-org/'+'W'*80)]
    run(rows,stress)
    bubble=ElementTree.parse(root/'assets/cover.svg').find('.//*[@id="speech"]')
    assert bubble is not None and '…' in ''.join(bubble.itertext())
    assert 'M'*170 in (root/'COMMITS.md').read_text()
    old=content()
    for damaged in (daily[:30], daily[:-1]+[daily[-2]], daily[:-1]+[(label,-1)]):
        try:run(rows,days=damaged)
        except ValueError:pass
        else:raise AssertionError('invalid calendar was accepted')
        assert old==content()
    for damaged in ([],rows+[rows[-1]]):
        try:run(damaged)
        except ValueError:pass
        else:raise AssertionError('incomplete snapshot was accepted')
        assert old==content()
    print('PASS: merge, no-op, public commit, new repository, empty and duplicate data.')

partial={'incomplete_results': True}
finished={'incomplete_results': False,'items': [{'verified':True}]}
with patch.object(sync.time,'sleep'),patch.object(sync,'api',side_effect=[partial,finished]) as api:
    assert sync.complete('test')==finished and api.call_count==2
with patch.object(sync.time,'sleep'),patch.object(sync,'api',return_value=partial) as api:
    try:sync.complete('test')
    except ValueError:assert api.call_count==4
    else:raise AssertionError('partial GitHub search used')
print('PASS: partial response recovers or preserves the previous data.')

# The HTML is arranged by weekday. Match each tooltip by id, never by position.
def sample_calendar(records):
    cells=[]
    for i,(day,n) in enumerate(records):
        label='No' if not n else f'{n:,}'
        cells.append(f'<td id="c{i}" data-date="{day}"></td><tool-tip for="c{i}">{label} contribution{"s" if n!=1 else ""} on date.</tool-tip>')
    total=sum(n for _,n in records)
    return (f'<h2 id="js-contribution-activity-description">{total:,} contributions in the last year</h2>'
        f'<div data-graph-url="/calendar" data-from="{records[0][0]}" data-to="{records[-1][0]}">'
        +''.join(reversed(cells))+'</div>')
def parse(html):
    graph=PublicCalendar()
    graph.feed(html)
    return graph.checked(date.fromisoformat(daily[-1][0]))
sample=sample_calendar(daily)
assert parse(sample)==daily
for invalid in [sample.replace('contributions in','events in'),sample.replace('for="c0"','for="missing"'),
                sample.replace('id="c1"','id="c0"'),sample.replace('">1 contribution on','">2 contributions on') if any(n==1 for _,n in daily) else '']:
    try:parse(invalid)
    except ValueError:pass
    else:raise AssertionError('inconsistent contribution total or cell accepted')
print('PASS: calendar dates, count, completeness and tooltip matching.')
