# Data boundaries and methodology

## Source

- **Epoch AI ECI.** [Official benchmarked models CSV](https://epoch.ai/data/benchmarked_models.csv), with capability estimates and intervals. [ECI methodology and results](https://epoch.ai/eci), CC BY 4.0. The chart includes models with public hosted/API or downloadable weight access and valid dates and measured scores. It does not include unmeasured models or invent scores. Parameter counts and release metadata come from the CSV.

ECI estimates overall capability across generations. Close scores have uncertainty, and task-specific performance can differ. Scores retain the source scale and release dates. The data snapshot date is distinct from the release date. When access is classified by current metadata, the release date is not necessarily the date on which weights became downloadable. This is a retrospective comparison, not an availability history. Open weights does not imply an OSI-approved license.

## Statistics

For each filtered dataset, keep the highest score per base model, organization and release date at the selected reasoning effort. For a class, sort by release date and take the cumulative maximum. Use a stair-step line, and plot representative measured observations separately. Before a selected start date, retain the previous record as the starting level. The displayed fit only uses record-breaking points inside the selected date range.

The optional line chart connects actual record points with straight segments. It does not enter the score or lag calculations. A fitted projection uses ordinary least squares on the record points (minimum 3 points) with elapsed days as the predictor. Use the fitted slope but start the projected line at the latest observed frontier score at the selected end. The extrapolation lasts one year after the selected end. The extrapolation is a statistical illustration, not a forecast of AI releases. Do not interpret a lack of projection as a prediction of stagnation.

For each open group versus closed, use the overlap of the observed frontier score ranges. Evaluate 21 equally spaced thresholds, including endpoints. Record the first date each group reached or exceeded each threshold. Compute the median difference (open minus closed) in months using 365.2425/12 days per month, and report the number of thresholds. A negative value means open weights led in this selected dataset. Do not extrapolate when there is no overlapping score range.

## Updates

`scripts/refresh_open.py` updates the sole permitted Epoch AI data source when its official contents change. It also accepts a local CSV for reviewed updates. The workflow validates coverage and records before deployment. Retain the last valid snapshot on failure. The MIT license applies to code only; ECI data retain CC BY 4.0 attribution.
