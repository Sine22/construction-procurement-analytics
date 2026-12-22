# Construction procurement: price-exception analytics

Independent data-science portfolio demonstration using entirely synthetic data. It is not Woh Hup data, work performed for Woh Hup, or an SAP implementation. Names, prices, quantities and suppliers are invented; monetary units are arbitrary.

## Business question
How might a procurement analyst monitor spending and prioritize unusually high unit prices for human review? The output is a review queue, not a finding of error or fraud.

## Approach
The script generates 1,920 orders over 24 months across four broad material categories (seed 42). It injects high-price cases into the final six months only. The first 18 months form the historical baseline; the last six are a temporal holdout.

For each category, the training median and median absolute deviation (MAD) define a robust score: 0.6745 × (unit price − median) / MAD. A score above 3.5 is flagged. The threshold is illustrative, not calibrated to business costs. Injected labels are used only to evaluate the holdout, not to score it.

The summary reports true positives, false positives, false negatives, precision and recall against the injected cases. This is a controlled smoke test, not evidence of performance on real orders: the same generator defines both normal prices and the injected cases.

## Outputs
After running, `outputs/overview.png` shows monthly synthetic spending and holdout flags by category. `review_queue.csv` ranks flagged orders by score; `holdout_scored.csv` includes labels for evaluation. `baseline.csv`, `synthetic_orders.csv` and `summary.txt` make the calculation reproducible.

![Synthetic procurement overview](outputs/overview.png)

## Run
With Python 3 and numpy, pandas and matplotlib installed, run `python procurement.py` from the project folder. The script writes or overwrites the generated files in `outputs/`. It includes assertions for basic data and split checks.

## Interpretation and next steps
A reviewer would check the item specification, unit of measure, contract terms and supporting documents before acting. A category-wide baseline is too coarse for production: genuine variation, inflation, supplier mix and changing volumes can create false flags. The synthetic distribution has no missing records or realistic drift.

With approved real data, group comparable items and units, validate data quality and dates, test on later periods, and choose thresholds with users based on review capacity and error costs. Track reviewed outcomes and recalibrate as prices change. Never infer fraud from this score alone.
## Interactive scenario and animation

Open `index.html` in a modern browser to explore a hypothetical quotation. Select a category and change the price and quantity; the bar chart and spend figures update with browser-side transitions. These are scenarios, not forecasts or observed orders, and use arbitrary units.

The page embeds a snapshot of the four medians and MADs from `outputs/baseline.csv`. If the data generator or its seed changes, update the page's snapshot to match. The score is computed on the unrounded scenario price, while displayed values are rounded. As in the analysis, only a robust z-score strictly greater than 3.5 suggests review.

`procurement-story.mp4` is a pre-rendered 29-second Manim walkthrough of the synthetic results; it does not change when the controls move. The live chart is HTML, CSS and JavaScript. To reproduce the video after generating the outputs, install Manim separately and run `manim -qm procurement_story.py ProcurementStory` from this folder. Rendering was tested with Manim 0.22.1.
