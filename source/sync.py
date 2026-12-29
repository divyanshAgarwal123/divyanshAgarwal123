"""Fetch publicly visible contributions, validate a fresh render, then replace only changed files."""
import time, json, os, re, subprocess, sys, tempfile, shutil
from pathlib import Path
from datetime import date, datetime, timezone, timedelta
from urllib.parse import urlencode
from days import public_days, write_days
ROOT=Path(__file__).resolve().parents[1]
USER='divyanshAgarwal123'
PROJECT=USER+'/'+USER
def api(endpoint,**fields):
    request=['gh','api',endpoint+('?' + urlencode(fields) if fields else '')]
    # Do not retry 4xx responses. In particular, leave a rate-limited
    # snapshot intact until the next scheduled run.
    for delay in (0,10,35):
        if delay:time.sleep(delay)
        try:
            return json.loads(subprocess.check_output(request,stderr=subprocess.PIPE,timeout=45))
        except subprocess.CalledProcessError as exc:
            status=re.search(rb'HTTP (\d{3})',exc.stderr)
            if delay==35 or not status or int(status[1])<500:
                sys.stderr.buffer.write(exc.stderr)
                raise
        except subprocess.TimeoutExpired:
            if delay==35:raise

def complete(endpoint,**fields):
    # Search can return HTTP 200 and only partial results. Never publish these.
    for pause in (0,5,15,35):
        if pause:time.sleep(pause)
        data=api(endpoint,**fields)
        if data.get('incomplete_results') is False:return data
    raise ValueError('GitHub returned partial search results after four attempts')

def search(kind,q,**opts):
    def page(n):
        return complete('search/'+kind,q=q,per_page=100,page=n,**opts)
    p=page(1)
    if p['total_count']>1000: return None
    rows=p['items']
    for i in range(2,(p['total_count']+99)//100+1):
        time.sleep(1.5)
        rows+=page(i)['items']
    if len(rows)!=p['total_count']: raise ValueError('Result count changed during refresh')
    return rows

def merged(start,stop):
    query=f'is:public is:pr is:merged author:{USER} -user:{USER} merged:{start}..{stop}'
    rows=search('issues',query,sort='created',order='asc')
    if rows is None:
        if start==stop: raise ValueError('Too many merges in one day')
        mid=start+(stop-start)//2
        return merged(start,mid)+merged(mid+timedelta(days=1),stop)
    out=[]
    for item in rows:
        url=item['html_url']
        stamp=item['pull_request']['merged_at']
        match=re.fullmatch('https://github.com/([A-Za-z0-9_.-]+)/[A-Za-z0-9_.-]+/pull/[0-9]+',url)
        if not (match and match[1].lower()!=USER.lower() and item['user']['login'].lower()==USER.lower() and
                stamp and start<=date.fromisoformat(stamp[:10])<=stop):
            raise ValueError('Unexpected merge record')
        out.append((stamp,url))
    return out

def commits():
    # Fetch just the latest 12 distinct commits. No private repositories, email, bodies or credentials.
    data=complete('search/commits',q=f'author:{USER} is:public -repo:{PROJECT}',sort='committer-date',order='desc',per_page=30)
    result={}
    for row in data['items']:
        repo=row['repository']
        name=repo['full_name']
        sha=row['sha']
        if repo.get('private') is not False or (row.get('author') or {}).get('login','').lower()!=USER.lower():continue
        if not re.fullmatch('[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',name) or name.lower()==PROJECT.lower():continue
        if not re.fullmatch('[0-9a-f]{40}',sha) or sha in result:continue
        subject=row['commit']['message'].split('\n',1)[0]
        subject=' '.join(''.join(c for c in subject if c.isprintable()).split())[:170] or '(no subject)'
        result[sha]=dict(sha=sha,repo=name,subject=subject,date=row['commit']['committer']['date'])
        if len(result)==12:break
    if not result: raise ValueError('No verified public commits')
    return list(result.values())

def refresh():
    today=datetime.now(timezone.utc).date()
    rows=sorted(merged(date(2021,1,1),today))
    if not rows or len({u for _,u in rows})!=len(rows):raise ValueError('Empty or duplicate merge results')
    daily=public_days(USER)
    log=commits()
    # Avoid a synthetic profile commit when only the clock has moved.
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
        stage=Path(tmp)
        (stage/'source').mkdir()
        (stage/'assets').mkdir()
        shutil.copyfile(ROOT/'assets/portrait.png',stage/'assets/portrait.png')
        for f in ('draw.py','verify.py','motion.py','days.py','skyline.py','garden.py','cover.cjs','eyes.cjs'):
            shutil.copyfile(ROOT/'source'/f,stage/'source'/f)
        shutil.copyfile(ROOT/'README.md',stage/'README.md')
        write_days(stage/'source/days.tsv', daily)
        with (stage/'source/merges.tsv').open('w') as f:
            f.write('merged_utc\turl\n')
            for stamp,url in rows:f.write(stamp+'\t'+url+'\n')
        (stage/'source/commits.json').write_text(json.dumps(log,indent=2,ensure_ascii=False)+'\n')
        for f in ['draw.py','verify.py']:
            subprocess.run([sys.executable,'-B',str(stage/'source'/f)],check=True,cwd=stage)
        changed=[]
        for name in ['source/days.tsv','assets/garden.svg','source/merges.tsv','source/commits.json','assets/cover.svg',
                     'assets/mute.svg','assets/railgate.svg','assets/claimtrail.svg','SKYLINE.md','COMMITS.md','README.md','assets/scene.json']:
            before,after=ROOT/name,stage/name
            if not before.exists() or before.read_bytes()!=after.read_bytes():
                before.parent.mkdir(exist_ok=True)
                os.replace(after,before)
                changed.append(name)
        print(f'{sum(n for _,n in daily)} contributions over {len(daily)} days, {len(rows)} public merges, {len(log)} commits, {len(changed)} files changed')
        return changed
if __name__=='__main__': refresh()
