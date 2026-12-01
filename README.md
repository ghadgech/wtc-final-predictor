# WTC 2025–27 Final Predictor

A single-page app that shows each Test nation's chance of reaching the World Test Championship final (top two on points percentage), what each team needs to do, and a what-if panel to play out the remaining series.

Open `index.html` in Chrome or Edge. No install or server needed.

- Chances come from counting every possible combination of results in the remaining series (about 4 million), weighted by team strength and home advantage. Strength, draw rate and home advantage can be adjusted in the app.
- Standings and fixtures are as of 1 December 2026, compiled from Wikipedia. Check them against the ICC table. To update after new results, edit the `DATA` block at the top of the script in `index.html`.
- Percentages are model estimates, not official ICC projections.

## Explainer video

[`video/wtc-final-predictor-explainer.mp4`](video/wtc-final-predictor-explainer.mp4) is a 2½ minute walkthrough of the app. It is built by `video/make_video.py` (Python, Pillow, MoviePy and a local text-to-speech voice), so it can be re-rendered after the app changes.
