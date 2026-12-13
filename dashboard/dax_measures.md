# Dashboard Measures (DAX Reference)

- **Task:** Task 6 — Interactive dashboard (`task-06-dashboard`)
- **Owner:** Fatma
- **Power BI file:** [`bank_marketing.pbix`](bank_marketing.pbix) (renamed from `DA_Project.pbix`; the report inside is unchanged)
- **Model:** one table, `bank_clean`, loaded from `data/processed/bank_clean.csv` (41,176 calls, produced by Task 3)
- **Refresh instructions:** [`README.md`](README.md)

The report uses four explicit measures. Everything else on the pages is a column used directly
(category axis, slicer, donut legend), so these four are the whole calculation layer of the dashboard.

> The measure names and the fields each visual uses were read from the report definition inside the `.pbix`.
> The DAX below is the documented definition of each measure; if a formula in the model differs, change it here
> so the file and the report stay in step.

## Measures

### 1. Total Calls

Number of calls in the current filter context. The denominator of every rate on the dashboard.

```dax
Total Calls = COUNTROWS ( bank_clean )
```

- Format: whole number, thousands separator
- Used by: `Total Calls` card, and the tooltips of the segment charts
- Full dataset, no slicers: **41,176**

### 2. Total Subscriptions

Number of calls that ended in a subscription. `y_binary` is 1 exactly when `y = "yes"`, so counting the rows
with `y = "yes"` and summing `y_binary` give the same number; use whichever the model already has.

```dax
Total Subscriptions =
CALCULATE ( COUNTROWS ( bank_clean ), bank_clean[y] = "yes" )
```

Alternative with the same result: `Total Subscriptions = SUM ( bank_clean[y_binary] )`

- Format: whole number, thousands separator
- Used by: `Subscriptions` card, tooltips of the segment charts
- Full dataset, no slicers: **4,639**

### 3. Subscription Rate

The conversion rate shown on every chart. `DIVIDE` returns blank instead of an error when a filter leaves
`Total Calls` empty, which is what keeps the small slicer combinations readable.

```dax
Subscription Rate = DIVIDE ( [Total Subscriptions], [Total Calls] )
```

- Format: percentage, 2 decimals
- Used by: `Conversion Rate` card and every `Subscription Rate by …` chart
- Full dataset, no slicers: **11.27%**
- The 11.27% figure is the reference line for the Task 4 EDA (`figures/`), so the dashboard and the notebook
  agree on the baseline

### 4. Average Call Duration

Mean call length in seconds. Descriptive only: `duration` is unknown before a call and is excluded from the
Task 5 model, so this measure must not be read as a predictor.

```dax
Average Call Duration = AVERAGE ( bank_clean[duration] )
```

- Format: whole number, suffix " s"
- Used by: `AVG. Call Duration` card
- Full dataset, no slicers: **258 s** (mean), 449 s for subscribers and 164 s for non-subscribers

## Columns used by the report

| Column | Type | Used as |
|---|---|---|
| `y` | text (`yes` / `no`) | donut legend, subscription counts |
| `y_binary` | 0 / 1 | target in `Total Subscriptions` |
| `duration` | integer (seconds) | `Average Call Duration` |
| `age_group` | text | age chart axis |
| `job` | text | job chart axis |
| `education` | text | education chart axis and slicer |
| `marital` | text | marital chart axis and slicer |
| `has_any_loan` | text | loan status chart axis |
| `contact` | text | channel chart axis and slicer |
| `month` | text (`mar` … `dec`) | monthly chart axis and slicer |
| `day_of_week` | text (`mon` … `fri`) | day chart axis |
| `campaign_bucket` | text (`1`, `2 to 3`, `4+`) | campaign intensity chart axis |
| `poutcome` | text | previous outcome chart axis |
| `quarter`, `season`, `campaign_year`, `euribor_level` | text / integer | period charts and slicers |

## Pages and the measures they use

| Page | Visuals | Measures |
|---|---|---|
| 1. Understanding Customer Behavior & Campaign Performance | 4 cards (Total Calls, Subscriptions, Conversion Rate, AVG. Call Duration), subscription donut, age chart, contact chart, slicer on `campaign_year` / `contact` / `month` | all four |
| 2. Understanding Which Customer Segments Respond Better | marital, loan status, job and education charts, two slicers | Subscription Rate, Total Calls, Total Subscriptions |
| 3. Evaluating Contact Strategies, Campaign Timing & Customer Response | day of week, monthly performance, campaign bucket, previous outcome charts, one slicer | Subscription Rate, Total Calls, Total Subscriptions |
| 4. Exploring the Relationship Between Economic Conditions and Subscription Behavior | euribor level, quarter, season, year charts, one slicer | Subscription Rate, Total Calls, Total Subscriptions |
| 5. Turning Data Insights into Smarter Marketing Decisions | text panels summarising the findings | none |

## Conventions

- Rates are always shown as percentages with 2 decimals; counts use a thousands separator.
- Every rate chart keeps the same green/grey logic as the Task 4 figures: green for the subscription rate,
  and the overall 11.27% as the visual reference point.
- Slicers filter the pages, so a card and a chart on the same page always describe the same filtered population.
  Clear the slicers before quoting a number in the report or the presentation.
