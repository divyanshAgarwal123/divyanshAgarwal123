# How the garden and cover update

[The workflow](../.github/workflows/pune-skyline.yml) checks GitHub at minutes 24 and 54 of every hour in UTC. It also runs on pushes to main and accepts manual runs. It only publishes when the public records or artwork change.

- The speech bubble cycles through three recent commit subjects, seven seconds each. [The log](../COMMITS.md) links to up to twelve public commits returned by GitHub search. Profile edits are excluded.
- The cover shows the last 35 days in chronological order. The latest building is mint. A pink rooftop beacon marks a day with one or more external PR merges by UTC date. Merges never add extra points to the calendar.
- The [Day to Night garden](../SKYLINE.md) draws one square per day from [days.tsv](days.tsv). Weekly totals control plant growth and butterflies. Gold diamonds in the calendar mark the exact UTC merge dates. The runner groups nearby pickups to leave time for landings. Reduced motion shows a still night scene.
- [The calendar reader](days.py) fetches the signed-out GitHub contribution grid without credentials. It matches tooltips to dates and verifies the displayed total, continuity and date range. If GitHub changes the markup or returns incomplete data, the workflow fails before replacing the published graphics.
- The cover uses an embedded portrait, original vector lettering, drawn eyelid poses and CSS animation. Reduced motion leaves the latest commit visible.

## Rebuild locally

Use Python 3.10 or later and Node.js 20 or later. The renderer uses the standard libraries. Run these commands from the repository root.

```sh
python3 -B source/draw.py
python3 -B source/verify.py
python3 -B source/test_refresh.py
```

To fetch public data with an authenticated GitHub CLI, run `python3 -B source/sync.py`. The script renders and validates new files in a temporary copy before replacing the last successful snapshot. It does not perform a Git push.

Edit [cover.cjs](cover.cjs) for lettering, [eyes.cjs](eyes.cjs) for blinks, [motion.py](motion.py) for the speech bubble and project panels, [skyline.py](skyline.py) for the 35-day skyline, and [garden.py](garden.py) for the full year.
