"""Daily totals from the same anonymous calendar that GitHub shows visitors."""
from datetime import date, datetime, timedelta, timezone
from html.parser import HTMLParser
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
import re
import time


class PublicCalendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cells, self.counts = {}, {}
        self.target = None
        self.total = self.first = self.last = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'data-graph-url' in a and 'data-from' in a and 'data-to' in a:
            self.first, self.last = a['data-from'][:10], a['data-to'][:10]
        if tag == 'td' and 'data-date' in a:
            key = a.get('id')
            if not key or key in self.cells:
                raise ValueError('Duplicate or missing day ID')
            self.cells[key] = a['data-date']
        if tag == 'h2' and a.get('id') == 'js-contribution-activity-description':
            self.target = 'total'
        if tag == 'tool-tip' and a.get('for') in self.cells:
            self.target = self.cells[a['for']]
        if self.target:
            self.text = ''

    def handle_data(self, text):
        if self.target:
            self.text += text

    def handle_endtag(self, tag):
        if not self.target or tag not in ('h2', 'tool-tip'):
            return
        match = re.match(r'\s*(No|[\d,]+)\s+contributions?\b', self.text, re.I)
        if not match:
            raise ValueError('Unreadable contribution count')
        value = match[1].replace(',', '')
        n = 0 if value.lower() == 'no' else int(value)
        if self.target == 'total':
            self.total = n
        elif self.target in self.counts:
            raise ValueError('Duplicate calendar date')
        else:
            self.counts[self.target] = n
        self.target = None

    def checked(self, today):
        self.close()
        days = sorted(self.counts.items())
        if not days or len(days) != len(self.cells) or sum(self.counts.values()) != self.total:
            raise ValueError('Calendar does not match the published contribution total')
        if (days[0][0], days[-1][0]) != (self.first, self.last):
            raise ValueError('Truncated calendar')
        validate(days)
        if abs((today - date.fromisoformat(self.last)).days) > 1:
            raise ValueError('Outdated calendar')
        return days


def validate(days):
    if not 365 <= len(days) <= 372:
        raise ValueError('Expected a full year of contribution data')
    start = date.fromisoformat(days[0][0])
    for i, (label, count) in enumerate(days):
        if label != (start + timedelta(days=i)).isoformat() or type(count) is not int or count < 0:
            raise ValueError('Invalid or missing day in contribution history')


def public_days(user):
    # Deliberately use no cookies or token. Never expose signed-in activity here.
    request = Request(f'https://github.com/users/{user}/contributions',
                      headers={'Accept': 'text/html', 'Accept-Language': 'en-US',
                               'User-Agent': f'{user}-public-profile-skyline'})
    for wait in (0, 5, 15):
        if wait:
            time.sleep(wait)
        try:
            with urlopen(request, timeout=25) as response:
                html = response.read().decode('utf-8')
            break
        except (URLError, TimeoutError) as error:
            if wait == 15 or (isinstance(error, HTTPError) and error.code < 500):
                raise
    graph = PublicCalendar()
    graph.feed(html)
    return graph.checked(datetime.now(timezone.utc).date())


def write_days(path, rows):
    validate(rows)
    path.write_text('date\tcontributions\n' + ''.join(f'{day}\t{n}\n' for day, n in rows))


def read_days(path):
    rows = [(day, int(n)) for day, n in (line.split('\t') for line in path.read_text().splitlines()[1:])]
    validate(rows)
    return rows
