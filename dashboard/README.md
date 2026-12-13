# Dashboard: `bank_marketing.pbix`

Power BI report for the Bank Marketing project (Task 6). Five pages:

1. Understanding Customer Behavior & Campaign Performance
2. Understanding Which Customer Segments Respond Better
3. Evaluating Contact Strategies, Campaign Timing & Customer Response
4. Exploring the Relationship Between Economic Conditions and Subscription Behavior
5. Turning Data Insights into Smarter Marketing Decisions

The measures behind the pages are documented in [`dax_measures.md`](dax_measures.md).

## Where the data comes from

The report reads **`data/processed/bank_clean.csv`** (41,176 calls, 30 columns). That file is produced by
`notebooks/02_data_preparation.ipynb` (Task 3) and is the same file the Task 4 EDA uses, so the dashboard, the
notebook and the insights document all describe one dataset. The dashboard does not use `bank_model.csv`: it has no
`duration` column, and call duration is one of the dashboard cards.

The CSV path stored inside `bank_marketing.pbix` today is
`C:\Users\P.C\Downloads\DA_Project\bank_clean.csv`. That is an absolute path on the machine the report was built
on, not the repository copy: Power Query reads it with
`Csv.Document(File.Contents("C:\Users\P.C\Downloads\DA_Project\bank_clean.csv"), [Delimiter=",", Columns=30, Encoding=1252, QuoteStyle=QuoteStyle.None])`.
Anyone opening the report on another machine sees a broken source until they run the Change Source steps below. The
file name, the 30 columns and the comma delimiter match the repository copy of `bank_clean.csv`.

## How to refresh the dashboard on your machine

1. Download or pull the repository so that `data/processed/bank_clean.csv` exists locally.
2. Open `dashboard/bank_marketing.pbix` in Power BI Desktop.
3. **Home → Transform data → Data source settings** and select the CSV source, then **Change Source**.
4. Point it at your own copy of the file, for example
   `C:\Users\<you>\Projects\bank-marketing-project\data\processed\bank_clean.csv`, and confirm.
5. **Home → Refresh**. The four cards (Total Calls, Subscriptions, Conversion Rate, AVG. Call Duration) and all
   charts update from the file.
6. Save the file. Do not commit a `.pbix` that points at a personal folder path as the only source; if Power BI
   asks to fix the path when someone else opens the file, steps 3–5 are what they need.

There is no scheduled refresh and no server: the report is a desktop file over a local CSV. Refresh it only when
`bank_clean.csv` changes (that is, when Task 3 is re-run). The dataset is a fixed 2008–2010 extract, so a refresh
reproduces the same numbers.

## Screenshots

`dashboard/screenshots/` holds one PNG per report page, captured from Power BI Desktop:

| File | Page |
|---|---|
| `page_overview.png` | 1. Understanding Customer Behavior & Campaign Performance (KPI cards, subscription donut, age and contact charts) |
| `page_customer_segments.png` | 2. Understanding Which Customer Segments Respond Better |
| `page_campaign_timing.png` | 3. Evaluating Contact Strategies, Campaign Timing & Customer Response |
| `page_economic_context.png` | 4. Exploring the Relationship Between Economic Conditions and Subscription Behavior |
| `page_recommendations.png` | 5. Turning Data Insights into Smarter Marketing Decisions |

All five pages are covered. Screenshots are not produced by the notebooks, so they have to be re-taken by hand
whenever a page changes; keep the same file names so the report and presentation can link to them.

## Notes

- The file was previously named `DA_Project.pbix` and was renamed to `bank_marketing.pbix` to match the project
  naming in the README. The rename does not change the report.
- Open the file with a current Power BI Desktop; older versions may refuse to open a report saved by a newer one.
- The report is a single-table model (`bank_clean`) with no relationships to maintain.
