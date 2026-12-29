# How the cover updates

[The workflow](../.github/workflows/pune-skyline.yml) checks GitHub at minutes 17 and 47 of every hour. It also accepts manual runs. It only publishes when the public records or artwork change.

- The speech bubble cycles through three recent commit subjects, seven seconds each. [The log](../COMMITS.md) links to up to twelve public commits returned by GitHub search. Profile edits are excluded.
- Each building represents a public repository outside my account. Each lit window corresponds to a [merged pull request](../SKYLINE.md). The pink window marks the most recent merge.
- The cover uses an embedded portrait, original vector lettering, drawn eyelid poses and CSS animation. Reduced motion leaves the latest commit visible.

## Rebuild locally

Use Python 3.10 or later and Node.js 20 or later. The renderer uses the standard libraries. Run these commands from the repository root.

```sh
python3 -B source/draw.py
python3 -B source/verify.py
python3 -B source/test_refresh.py
```

To fetch public data with an authenticated GitHub CLI, run `python3 -B source/sync.py`. The script renders and validates new files in a temporary copy before replacing the last successful snapshot. It does not perform a Git push.

Edit [cover.cjs](cover.cjs) for lettering, [eyes.cjs](eyes.cjs) for blinks and [motion.py](motion.py) for the speech bubble, skyline and project panels.
