"""Exercise the real refresh path offline in a temporary project. No remote writes."""
from pathlib import Path
from tempfile import TemporaryDirectory
import csv,json,shutil,sys
from unittest.mock import patch
from xml.etree import ElementTree
import sync
src=Path(__file__).resolve().parents[1]
with TemporaryDirectory() as tmp:
    root=Path(tmp)
    shutil.copytree(src/'source',root/'source')
    shutil.copyfile(src/'README.md',root/'README.md')
    (root/'assets').mkdir()
    shutil.copyfile(src/'assets/portrait.png',root/'assets/portrait.png')
    rows=[(d['merged_utc'],d['url']) for d in csv.DictReader((root/'source/merges.tsv').open(),delimiter='\t')]
    logs=json.loads((root/'source/commits.json').read_text())
    def run(rows,log=logs):
        with patch.object(sync,'ROOT',root), patch.object(sync,'merged',return_value=rows),patch.object(sync,'commits',return_value=log):
            return sync.refresh()
    def scene():return json.loads((root/'assets/scene.json').read_text())
    def windows():
        return set(e.attrib['id'] for e in ElementTree.parse(root/'assets/cover.svg').iter() if e.get('id','').startswith('pr-'))
    def content():
        return {f.relative_to(root):f.read_bytes() for f in root.rglob('*') if f.is_file()}
    run(rows[:-1])
    before=scene()
    old_lights=windows()
    run(rows)
    after=scene()
    assert after['last']==rows[-1][1] and after['total']==before['total']+1
    assert len(windows())==len(old_lights)+1
    if len(before['towers'])==len(after['towers']):assert old_lights.issubset(windows())
    assert not run(rows)
    assert len(before['commits'])==len(after['commits'])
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
    run(rows+[(rows[-1][0],'https://github.com/zz-fixture/demo/pull/1')])
    assert len(scene()['towers'])==len(after['towers'])+1
    old=content()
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
