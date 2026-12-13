# EDA and Visualization Insights

- **Task:** Task 4 — EDA and Visualization (`task-04-eda-dashboard-fixes`)
- **Owner:** Bassant Elkady
- **Notebook:** [`notebooks/03_eda.ipynb`](../notebooks/03_eda.ipynb) (runs top to bottom, re-creates every figure)
- **Data:** `data/processed/bank_clean.csv` — 41,176 calls, 30 columns, produced by Task 3
- **Figures:** 12 PNG files in [`figures/`](../figures), listed at the end of this document
- **Colour convention in every figure:** green `#2E8B57` = subscribed, grey `#9AA0A6` = not subscribed, navy dashed line `#142B4A` = the overall subscription rate of 11.27%

Every number below is printed by the notebook (section 13 collects them in one place), so each statement can be
checked against the executed cells. All of them are **descriptive associations in this dataset**, not causal
effects, and none of them is a guarantee about a future campaign.

---

## Finding 1 — The target is strongly imbalanced: 11.27% of calls end in a subscription

4,639 of 41,176 calls subscribed and 36,537 did not, an imbalance of **7.88 : 1** (Figure 1).
Any model or dashboard that is judged by accuracy alone will look good while finding almost no subscribers,
which is why Task 5 reports recall, ROC-AUC and lift instead of accuracy only. Every segment comparison in this
document is stated as a rate, never as a count of subscribers.

## Finding 2 — A successful previous campaign is the strongest single signal in the data

| Previous campaign outcome (`poutcome`) | Calls | Subscribers | Subscription rate |
|---|---:|---:|---:|
| success | 1,373 | 894 | **65.11%** |
| failure | 4,252 | 605 | 14.23% |
| nonexistent (no previous campaign) | 35,551 | 3,140 | 8.83% |

Clients with a previous success convert **7.37 times** more often than clients the bank has never called.
Those 1,373 clients are only **3.33%** of the calls but hold **19.27%** of all subscriptions in the dataset
(Figure 7). The related flag `previously_contacted` (1,515 calls) points the same way: 63.83% against 9.26% for
clients not contacted before.

*Caveat:* `poutcome` only exists for clients who are already in the bank's records, so this signal cannot be used
to find new clients; it is a prioritisation rule for the existing base. The 1,373 "success" rows are one previous
campaign's outcome, so the rate is an association with that campaign, not proof that calling them again will work.

## Finding 3 — Cellular contact converts 2.82 times better than telephone

Cellular calls converted at **14.74%** (3,852 of 26,135) against **5.23%** (787 of 15,041) for telephone calls
(Figure 5). The channel is chosen by the campaign, and part of the gap is likely client mix rather than the channel
itself, so the practical reading is: telephone-only clients need a different approach, not that the channel is the
cause.

## Finding 4 — Students and retired clients convert far above average, but the volume sits elsewhere

| Job | Calls | Subscribers | Rate |
|---|---:|---:|---:|
| student | 875 | 275 | **31.43%** |
| retired | 1,718 | 434 | **25.26%** |
| unemployed | 1,014 | 144 | 14.20% |
| admin | 10,749 | 1,388 | 12.91% |
| technician | 6,739 | 730 | 10.83% |
| services | 3,967 | 323 | 8.14% |
| blue-collar | 9,253 | 638 | 6.90% |

Students convert **4.56 times** and retired clients **3.66 times** more often than blue-collar clients, the lowest
group (Figure 3). The two high-rate groups are also the smallest of the large groups (875 and 1,718 calls), while
admin, technician and blue-collar together carry 26,741 calls at 6.90%–12.91%. Targeting should therefore combine
the high-rate small segments with a cheaper treatment for the large low-rate ones.

## Finding 5 — Age: the 66+ group converts at 46.93%, but it is only 1.50% of the calls

Customers aged 66+ subscribed on 290 of 618 calls (**46.93%**), the 17–25 group on 349 of 1,665 (**20.96%**), and
the 36–45 core of the base on 1,092 of 12,839 (**8.51%**), which is the lowest rate of all age groups (Figure 2).
The 66+ group holds **6.25%** of all subscriptions from 1.50% of the calls.

*Caveat:* 618 calls is a small sample, and the 66+ rate rests on 290 subscribers, so it is less stable than the
rates of the large groups. It is a reason to test the segment, not a firm per-client expectation.

## Finding 6 — Most of the conversion happens on the first contact of a campaign

| Contacts in this campaign | Calls | Subscribers | Rate |
|---|---:|---:|---:|
| 1 | 17,634 | 2,299 | **13.04%** |
| 2 to 3 | 15,908 | 1,785 | 11.22% |
| 4 or more | 7,634 | 555 | **7.27%** |

The first call converts **1.79 times** more often than the fourth and later calls (Figure 6, right panel). The
campaign distribution itself is a long tail (Figure 6, left panel): the mean is **2.57** contacts, the median is
**2**, the maximum is **56**, and **81.46%** of all calls fall inside the first three contacts. Only 157 calls go
beyond 20 contacts, so the "4 or more" bucket is driven by a small set of heavily retried clients.

*Caveat:* the direction of this relationship is not established. Agents may keep calling clients who seem
reachable, and a client who has already said no is contacted again, so the low rate at 4+ contacts is partly a
consequence of earlier failures. It supports capping repeat attempts as a cost-saving rule, not a claim that extra
calls reduce the chance of a sale.

## Finding 7 — Month, campaign year and the economy move together; the calendar blocks are unbalanced

| Calendar month | Calls | Subscribers | Rate |
|---|---:|---:|---:|
| mar | 546 | 276 | 50.55% |
| sep | 570 | 256 | 44.91% |
| oct | 717 | 315 | 43.93% |
| dec | 182 | 89 | 48.90% |
| apr | 2,631 | 539 | 20.49% |
| jul | 7,169 | 648 | 9.04% |
| may | 13,767 | 886 | **6.44%** |

Monthly rates run from 6.44% (May) to 50.55% (March), but March, September, October and December together are only
**2,015 calls (4.89% of the data)**, and May alone is **33.43%** of all calls (Figure 8). The same pattern appears in
the period variables: 2008 converted at 4.84% (1,339 of 27,682), 2009 at 19.47% (2,227 of 11,436) and 2010 at
**52.14%** (1,073 of 2,058), and a low Euribor 3-month level converts at **24.46%** (3,300 of 13,494) against
**4.80%** (1,157 of 24,080) at a high level, a ratio of 5.09 (Figures 8 and 10).

Day of week is almost flat by comparison: 9.95% on Monday, 12.11% on Thursday, and the rest in between (Figure 9).

*Caveat:* the monthly differences are confounded with the campaign year and the economic climate, and there is no
January or February block at all. They should be read as a description of the 2008–2010 period, not as a seasonality
rule for a future campaign. The economic indicators describe the month, not the client, so they cannot be used to
target an individual.

## Finding 8 — Call duration separates the outcomes, but only after the call ends

Subscribers' median call duration was **449 seconds** against **164 seconds** for clients who did not subscribe
(Figure 11), 48.61% of the 3,464 calls longer than 600 seconds ended in a subscription, and the correlation between
`duration` and the target is **0.405**, the largest of the numeric variables (Figure 12).

This is a retrospective description of a successful call, not a usable predictor: duration is unknown before the
call and is excluded from `bank_model.csv` and from the Task 5 models to avoid leakage. The EDA keeps it only to
explain why the exclusion matters.

---

## Other patterns checked

- **Education** (Figure 4): the `unknown` group converts at 14.51% (251 of 1,730) and `university_degree` at 13.72%
  (1,669 of 12,164), while `basic_9y` is lowest at 7.82% (473 of 6,045). The 18 `illiterate` calls (22.22%) are too
  few to interpret and are left out of the chart, although the key-numbers cell prints them as the raw highest.
- **Marital status** (Figure 4, right panel): single clients convert at **14.01%** (1,620 of 11,564), divorced clients
  at **10.32%** (476 of 4,611) and married clients at **10.17%** (2,543 of 25,001), so single clients convert **1.38
  times** more often than married ones. The gap is far smaller than the gaps for `poutcome`, `contact` or `job`, so
  marital status is a supporting signal, not a ranking rule on its own.
- **Loan status** is charted in the dashboard (Task 6) only. It does not separate the outcomes as sharply as
  `poutcome`, `contact` or `job`, so it stayed out of the 12 figures.
- **No variable combination in this EDA is a targeting rule on its own.** Task 5 builds the ranked model that combines
  them, and Task 7 turns the findings into recommendations.

## Figures

| File | Shows |
|---|---|
| `fig01_target_distribution.png` | Subscribed vs not subscribed across all 41,176 calls, with the 7.88 : 1 imbalance |
| `fig02_age_distribution_and_rate.png` | Age distribution by outcome, and subscription rate by age group |
| `fig03_subscription_rate_by_job.png` | Subscription rate by job, bars labelled with call counts |
| `fig04_subscription_rate_by_education_and_marital.png` | Subscription rate by education (groups with at least 100 calls) and by marital status, side by side |
| `fig05_subscription_rate_by_contact.png` | Cellular vs telephone conversion |
| `fig06_campaign_distribution_and_rate.png` | Distribution of contacts per campaign (the long tail) and conversion by campaign bucket |
| `fig07_subscription_rate_by_poutcome.png` | Conversion by previous campaign outcome |
| `fig08_monthly_volume_and_rate.png` | Monthly conversion rate and monthly call volume, side by side |
| `fig09_subscription_rate_by_day_of_week.png` | Conversion by day of week |
| `fig10_subscription_rate_by_euribor_level.png` | Conversion by Euribor 3-month level |
| `fig11_call_duration_by_outcome.png` | Call duration distribution by outcome (leakage illustration) |
| `fig12_numeric_correlation_heatmap.png` | Correlation matrix of the numeric variables and the target |

## Limitations

- One bank, one period (May 2008 – November 2010, including the financial crisis), so the rates describe that period.
- Each row is a call, not a unique client, and there is no client ID: repeat contacts cannot be linked.
- No cost or revenue data, so the rates cannot be converted into a profit figure here.
- Every comparison is unadjusted. Groups differ in size, channel mix and period, and no significance testing is
  claimed; the notebook reports counts next to every rate so the reader can judge how much weight it carries.
