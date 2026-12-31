# 2332's AI Capability Trends

[Open the interactive chart](https://ap2332.github.io/ai-capability-trends/)

Compare language-model capability over time using the Epoch Capabilities Index (ECI). The site separates small open-weight models (≤40B total parameters), all open-weight models, and proprietary models. Small models are a subset of open-weight models.

## Features

- Use one source: Epoch AI ECI. The chart identifies the data snapshot and shows observed score intervals.
- Filter by date with a two-handle slider or exact date fields, developer, model, and measured reasoning effort. Turn each group on or off.
- Switch between exact step frontiers and straight line graphs. Line segments are visual interpolation only. Model points are hidden by default; hover near an observed frontier record, or focus it, to reveal it. Enable model points to inspect all observations. Select a point for the measured configuration and citation.
- Inspect the median time gap at common score thresholds. Enable or disable the 12-month linear extrapolation, anchored at the latest observed frontier.
- Export the displayed chart as a PNG. Switch between light and dark modes.
- Use English, Traditional Chinese (Taiwan), Simplified Chinese, Japanese, Korean, French, German, Spanish, Portuguese, Italian, Russian, or Arabic.

## Run locally

Python 3 is sufficient to serve the site. From the repository directory, run `python -m http.server 8000`. Open `http://localhost:8000`. No accounts, external fonts, tracking, or API keys are needed to view the site. To create a deployment with cache-safe filenames, run `python scripts/build_site.py _site`. The build ID changes whenever an asset or source data changes.

## Data and updates

Read [DATA.md](DATA.md) before updating the source. ECI estimates capability across model generations. Small score differences are uncertain, and the index does not establish equal performance on every task. Missing measurements remain missing.

The GitHub Actions workflow refreshes the CC BY 4.0 Epoch AI dataset. It preserves the last valid snapshot if retrieval or validation fails. It does not use a paid API.

## Tests

Run `node --test tests/stats.test.mjs` and `python scripts/validate.py`. For local browser checks, start the static server and run `python tests/browser.py` (requires Playwright and Chromium; set `CHROMIUM_PATH` if needed).

## Design

The [design specification](DESIGN.md) uses the chart as the main visual object. Referenced design guidance comes from UI UX Pro Max, Awesome DESIGN.md, Taste Skill and Impeccable. This project is independent of the benchmark publishers and these design tools.

## License

The original software is MIT licensed. Source data have separate terms. See [DATA.md](DATA.md). Google Sans is distributed under the [SIL Open Font License](OFL-GoogleSans.txt); see [font trademark notice](FONT-TRADEMARKS.md).
