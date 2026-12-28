# 2332's AI Capability Trends

[Open the interactive chart](https://ap2332.github.io/ai-capability-trends/)

Compare the measured capability frontier of language models over time. The site separates small open-weight models (≤40B total parameters), all open-weight models, and proprietary models. Small models are a subset of open-weight models.

## Features

- Select the Artificial Analysis Progress Index (default), Artificial Analysis Intelligence Index, Epoch Capabilities Index, Arena Text, LiveBench 2.0, llmrun Composite Score, Stanford HELM Capabilities, HELM Lite, or archived LiveBench 1.0.
- Select a benchmark version. The site does not combine scores from different versions or scales.
- Filter by date, developer, model, and measured reasoning effort. Turn each group on or off.
- Switch between exact step frontiers and straight line graphs. Line segments are visual interpolation only. Model points are hidden by default; hover near an observed frontier record, or focus it, to reveal it. Enable model points to inspect all observations. Select a point for the measured configuration and citation.
- Inspect the median time gap at common score thresholds. Enable or disable the 12-month linear extrapolation, anchored at the latest observed frontier. The Intelligence Index and LiveBench 2.0 are too recent for projections. Archived HELM and LiveBench 1.0 also do not project.
- Export the displayed chart as a PNG. Switch between light and dark modes.
- Use English, Traditional Chinese (Taiwan), Simplified Chinese, Japanese, Korean, French, German, Spanish, Portuguese, Italian, Russian, or Arabic.

## Run locally

Python 3 is sufficient to serve the site. From the repository directory, run `python -m http.server 8000`. Open `http://localhost:8000`. No accounts, external fonts, tracking, or API keys are needed to view the site.

## Data and updates

Read [DATA.md](DATA.md) before updating any source. The site keeps independent benchmark versions and snapshots separate. The expanded release includes historical HELM and LiveBench v1 results and the October 2026 llmrun composite. AA is a curated sample of public chart citations, not a full leaderboard mirror. Missing measurements remain missing. The user can select the more extensive open ECI dataset for wider historical coverage.

The main update path is a reviewed source update. GitHub Actions can refresh the permitted open datasets as a backup. It preserves the last successful snapshot if retrieval or validation fails, and never automatically extracts AA data. The workflow does not use a paid API.

## Tests

Run `node --test tests/stats.test.mjs` and `python scripts/validate.py`. For local browser checks, start the static server and run `python tests/browser.py` (requires Playwright and Chromium; set `CHROMIUM_PATH` if needed).

## Design

The [design specification](DESIGN.md) uses the chart as the main visual object. Referenced design guidance comes from UI UX Pro Max, Awesome DESIGN.md, Taste Skill and Impeccable. This project is independent of the benchmark publishers and these design tools.

## License

The original software is MIT licensed. Source data have separate terms. See [DATA.md](DATA.md). Google Sans is distributed under the [SIL Open Font License](OFL-GoogleSans.txt); see [font trademark notice](FONT-TRADEMARKS.md).
