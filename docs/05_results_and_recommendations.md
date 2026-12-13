# Results and Recommendations

- **Task:** Task 7 — Results and Interpretation (`task-07-results`)
- **Owner:** Basel
- **Inputs:** `notebooks/01`–`04`, `docs/01_quality_issues.md`, `docs/02_prep_log.md`, `docs/eda_insights.md`,
  `docs/model_comparison.md`, `data/processed/model_predictions.csv`, the Task 6 dashboard (`dashboard/`) and the
  12 figures in `figures/`
- **Audience:** the bank's marketing manager, and the project team preparing the final presentation and report

Every number in this document is copied from the file named next to it. Nothing here is a new analysis, with one
exception: the period-split check in Appendix A, which was run for this document on `data/processed/bank_model.csv`
and is reproducible with `scripts/time_split_check.py`.

---

## 1. Executive summary

1. **The campaign works, but it is spread too thin.** 4,639 of 41,176 calls ended in a subscription, 11.27%
   (`docs/eda_insights.md`, Finding 1). The other 88.73% of the calling effort produced nothing, and the bank has no
   way to tell in advance which call is which.
2. **The strongest client-level factors are the previous campaign outcome and the contact channel.** A client whose
   last campaign ended in a subscription converts at 65.11%, against 8.83% for a client the bank has never called
   (`docs/eda_insights.md`, Finding 2). Cellular contact converts at 14.74% against 5.23% for telephone
   (`docs/eda_insights.md`, Finding 3).
3. **Ranking the list is worth more than any single segment rule.** The Task 5 logistic regression puts 64.44% of all
   subscribers in the top 20% of a scored list, a lift of 3.22 (`docs/model_comparison.md`, "Lift and subscriber
   capture").
4. **That ranking is a within-period result, not a forecast.** Re-trained on 2008–2009 and tested on 2010, the same
   model scores ROC-AUC 0.5988 and captures 25.91% of subscribers in the top 20% (lift 1.29). See Appendix A. The
   model ranks clients well inside one campaign period and much less well across a change in the economic climate.
5. **The realistic recommendation is to rank the existing base, start with previous-success clients, move contact to
   cellular, cap repeat attempts, and treat the economy as the main external risk.** Section 5 turns this into seven
   prioritized actions; Section 6 quantifies what each one buys in calls and subscribers.

---

## 2. The business problem in numbers

| Fact | Number | Source |
|---|---:|---|
| Calls analysed | 41,176 | `docs/02_prep_log.md` |
| Subscriptions | 4,639 | `docs/02_prep_log.md` |
| Conversion rate | 11.27% | `docs/02_prep_log.md` |
| Non-subscriptions | 36,537 | `docs/02_prep_log.md` |
| Imbalance | 7.88 : 1 | `docs/eda_insights.md`, Finding 1 |
| Mean call duration | 258 s | `dashboard/dax_measures.md` |
| Period covered | May 2008 – Nov 2010 | `docs/01_quality_issues.md` |

One row is one marketing call, not one client, and there is no client identifier in the file
(`docs/01_quality_issues.md`, section 1). That single design fact shapes everything below: the bank can describe and
rank *calls*, and it cannot follow one person across campaigns. Any "client" language in this document means "the
client on that call".

The marketing manager's question — "who should we call, how, and how often" — is therefore answerable, but only at
the level of list ranking and segment rules, not at the level of an individual customer history.

---

## 3. What the data shows, and what it means

### 3.1 Previous campaign outcome is the strongest single signal

| Previous outcome | Calls | Subscribers | Rate |
|---|---:|---:|---:|
| success | 1,373 | 894 | **65.11%** |
| failure | 4,252 | 605 | 14.23% |
| nonexistent (never called) | 35,551 | 3,140 | 8.83% |

Source: `docs/eda_insights.md`, Finding 2.

**What it means.** The 1,373 clients with a successful previous campaign are 3.33% of the calls in the file but they
hold 19.27% of all subscriptions in it. A campaign that starts with that list and works down converts at 5.8 times
the file average for its first block of calls (65.11% against 11.27%), and 7.4 times the 8.83% rate for clients the
bank has never called, at no extra cost per call. This is the cheapest
single improvement available to the bank, because it needs no new model and no new data: it is a filter on a column
the bank already stores.

**The catch, which the manager should hear at the same time.** `poutcome` only exists for clients already in the
bank's records, so this rule finds no new clients; it prioritises the existing base. It is also one previous
campaign's outcome, not proof that calling those people again will work. The related flag `previously_contacted`
(1,515 calls) points the same way: 63.83% against 9.26% (`docs/eda_insights.md`, Finding 2).

### 3.2 The channel matters, and the cheap-looking channel is the expensive one

| Channel | Calls | Subscribers | Rate | Calls per subscriber |
|---|---:|---:|---:|---:|
| cellular | 26,135 | 3,852 | **14.74%** | 6.78 |
| telephone | 15,041 | 787 | 5.23% | 19.11 |

Source: rates from `docs/eda_insights.md`, Finding 3; the calls-per-subscriber column is calls ÷ subscribers from the
same two rows.

**What it means.** In practice, a telephone call costs the bank almost three times as many attempts per subscription
as a cellular call. If the bank is choosing where to put agent time, cellular is the better use of it. Part of the
gap is client mix — the bank chooses the channel, and older or landline-only clients skew telephone — so the honest
reading is "telephone-only clients need a different approach", not "switch the channel and the rate triples".

### 3.3 The high-rate segments are small, and the volume sits in the low-rate ones

| Segment | Calls | Subscribers | Rate |
|---|---:|---:|---:|
| students | 875 | 275 | **31.43%** |
| retired | 1,718 | 434 | **25.26%** |
| admin | 10,749 | 1,388 | 12.91% |
| technician | 6,739 | 730 | 10.83% |
| blue-collar | 9,253 | 638 | 6.90% |
| age 66+ | 618 | 290 | **46.93%** |
| age 36–45 | 12,839 | 1,092 | 8.51% |

Source: `docs/eda_insights.md`, Findings 4 and 5.

**What it means.** Students and retired clients convert 4.56 and 3.66 times more often than blue-collar clients, but
the two of them together are 2,593 calls, 6.3% of the file. The 66+ group converts at 46.93% on only 618 calls, which
is 1.50% of the file and 6.25% of all subscriptions. These segments are where a limited test budget belongs, not
where a national campaign belongs. Admin, technician and blue-collar together carry 26,741 calls at 6.90%–12.91%;
that is where the cost is, and it is the group the model and the contact-frequency rule in 3.4 are for.

Sample sizes are the reason to be careful here: the 66+ rate rests on 290 subscribers and the student rate on 275.

### 3.4 Most of the conversion happens on the first contact

| Contacts in this campaign | Calls | Subscribers | Rate | Calls per subscriber |
|---|---:|---:|---:|---:|
| 1 | 17,634 | 2,299 | **13.04%** | 7.67 |
| 2 to 3 | 15,908 | 1,785 | 11.22% | 8.91 |
| 4 or more | 7,634 | 555 | **7.27%** | 13.75 |

Source: rates from `docs/eda_insights.md`, Finding 6; calls per subscriber computed from the same rows.

**What it means.** The 7,634 calls in the "4 or more" bucket are 18.54% of the calling effort and produce 11.96% of
the subscriptions, at 13.75 calls per subscriber against 7.67 for a first call. Every additional attempt after the
third costs the bank almost twice as much as the first attempt per subscription won. That is the case for a cap,
with exceptions for clients the model scores highly.

The direction is not established: agents keep calling clients who seem reachable, and a client who already said no
gets called again, so part of the low rate at 4+ contacts is a consequence of earlier failures rather than their
cause (`docs/eda_insights.md`, Finding 6). The cap is justified as a cost rule, not as a claim that extra calls
destroy sales.

### 3.5 Timing and the economy move together

| Slice | Calls | Subscribers | Rate |
|---|---:|---:|---:|
| March | 546 | 276 | 50.55% |
| May | 13,767 | 886 | 6.44% |
| 2008 | 27,682 | 1,339 | 4.84% |
| 2009 | 11,436 | 2,227 | 19.47% |
| 2010 | 2,058 | 1,073 | **52.14%** |
| Low Euribor 3-month | 13,494 | 3,300 | **24.46%** |
| High Euribor 3-month | 24,080 | 1,157 | 4.80% |

Source: `docs/eda_insights.md`, Finding 7.

**What it means.** The calendar months with the highest conversion — March, September, October, December — are only
2,015 calls, 4.89% of the file, while May alone is 33.43% of it. Read as seasonality this would be a trap: the same
pattern tracks the campaign year (4.84% in 2008 to 52.14% in 2010) and the interest-rate level (24.46% at low
Euribor against 4.80% at high), and there is no January or February block at all. The period variables describe the
month the call happened in, not the client, so they cannot be used to target an individual.

The usable business statement is: demand for a term deposit is largely an interest-rate story in this data, and the
bank's campaign volume was highest in the worst year. Timing should be tested, not assumed.

Day of week is nearly flat — 9.95% on Monday to 12.11% on Thursday — so it is not a lever worth reorganising a
calling floor for (`docs/eda_insights.md`, Finding 7).

### 3.6 Segmentation combinations confirm the same story

| Segment | Calls | Subscribers | Rate |
|---|---:|---:|---:|
| Retired × previous success | 158 | 117 | 74.05% |
| Student × previous success | 118 | 84 | 71.19% |
| Admin × previous success | 447 | 292 | 65.32% |
| Age 66+ × previously contacted | 128 | 96 | 75.00% |
| Age 26–35 × never contacted | 14,309 | 1,418 | 9.91% |

Source: `docs/model_comparison.md`, "Customer segmentation".

**What it means.** Every high-rate combination contains the previous-success or previously-contacted condition. That
is the same signal as 3.1 arriving by a second route, and it is why the recommendation is to rank the existing base
rather than to hunt for demographic niches: the demographics on their own (age 26–35, never contacted, 9.91%) sit
close to the file average even in the largest group.

Several of these combinations hold only 118–211 clients, so their rates are less stable than the big groups, and the
100-client reporting threshold is a reporting rule, not a guarantee of precision (`docs/model_comparison.md`).

### 3.7 Call duration explains the past and cannot predict the future

Subscribers' median call duration was 449 s against 164 s for non-subscribers, 48.61% of the 3,464 calls longer than
600 s ended in a subscription, and `duration` correlates 0.405 with the target, the largest of the numeric variables
(`docs/eda_insights.md`, Finding 8).

**What it means.** A long call is a good conversation, and a good conversation is what a sale looks like. None of
that is available before the call is made, which is why `duration` is excluded from `bank_model.csv` and from every
Task 5 model. If it were left in, the model would score 0.9+ on the test set and would be useless in production. The
dashboard shows average call duration (258 s) as a *descriptive* card for the same reason.

### 3.8 What the dashboard adds

The Task 6 report (`dashboard/bank_marketing.pbix`, documented in `dashboard/dax_measures.md`) turns the same file
into five pages: overview, customer segments, campaign timing, economic context, and a recommendations page. It has
four measures — Total Calls (41,176), Total Subscriptions (4,639), Subscription Rate (11.27%) and Average Call
Duration (258 s) — and slicers on campaign year, contact and month, so any number can be re-cut for a period.

The segment pages agree with the EDA to the decimal: marital 14.01% / 10.32% / 10.17%, job 31.43% / 25.26% / 6.90%,
`poutcome` 65.11% / 14.23% / 8.83%, campaign buckets 13.04% / 11.22% / 7.27%, loan status 11.53% for clients with a
loan. The screenshots in `dashboard/screenshots/` show those values.

**What it means.** The manager can use the dashboard to re-check any figure in this document under a slicer, and the
recommendations page already states the same four headline actions in plain language. What the dashboard does *not*
have yet is a model page: no ROC curve, no lift or gain chart, no scored-list view. The lift numbers in section 4
therefore live in `docs/model_comparison.md` and this document only, and adding that page is the outstanding Task 6
item for the final presentation.

---

## 4. The model: what it is worth, and what it is not

### 4.1 Metrics on the held-out random split

| Metric | Logistic Regression | Random Forest |
|---|---:|---:|
| Accuracy | 0.8305 | 0.8754 |
| Precision | 0.3595 | 0.4497 |
| Recall | 0.6455 | 0.4720 |
| F1 | 0.4618 | 0.4606 |
| ROC-AUC | **0.8001** | 0.7851 |

Source: `docs/model_comparison.md`, "Model evaluation" and `data/processed/model_comparison.csv`. Test set: 8,236
calls, 928 subscribers, stratified 80/20 split, `random_state=42`.

Five-fold cross-validation on the training data gave 0.7908 ± 0.0076 for Logistic Regression and 0.7772 ± 0.0064 for
Random Forest, so the 0.80 is not a lucky split.

**What it means.** Logistic Regression is the model to use. It finds 64.5% of the subscribers in the test set while
Random Forest finds 47.2%, and it has the higher ROC-AUC. Its precision of 0.36 is the price: when it flags a client,
roughly one in three actually subscribes, against 11.27% for a random call. For a campaign where the cost of a call
is small relative to a term deposit, that trade is the right one.

### 4.2 Lift and capture

| Model | Targeted | Subscribers captured | Lift |
|---|---:|---:|---:|
| Logistic Regression | 10% | 44.72% | 4.47 |
| Logistic Regression | 20% | 64.44% | 3.22 |
| Logistic Regression | 30% | 73.06% | 2.44 |
| Random Forest | 20% | 61.64% | 3.08 |

Source: `docs/model_comparison.md`, "Lift and subscriber capture".

### 4.3 Decile view of the scored test set

Computed from `data/processed/model_predictions.csv` (8,236 rows, 928 subscribers). Decile 1 is the highest-scored
tenth of the list.

| Decile | Calls | Subscribers | Rate | Cumulative capture | Lift |
|---:|---:|---:|---:|---:|---:|
| 1 | 824 | 415 | 50.36% | 44.72% | 4.47 |
| 2 | 824 | 183 | 22.21% | 64.44% | 1.97 |
| 3 | 823 | 80 | 9.72% | 73.06% | 0.86 |
| 4 | 824 | 44 | 5.34% | 77.80% | 0.47 |
| 5 | 823 | 43 | 5.22% | 82.44% | 0.46 |
| 6 | 824 | 39 | 4.73% | 86.64% | 0.42 |
| 7 | 823 | 33 | 4.01% | 90.19% | 0.36 |
| 8 | 824 | 37 | 4.49% | 94.18% | 0.40 |
| 9 | 823 | 28 | 3.40% | 97.20% | 0.30 |
| 10 | 824 | 26 | 3.16% | 100.00% | 0.28 |

**What it means.** The ranking is not a gentle slope. The top tenth converts at 50.36%, the second at 22.21%, and
from the third decile down every group converts *below* the 11.27% base rate. In business terms, eight of the ten
deciles — 80% of the scored list — are worse than calling at random, and the bank should be willing to stop at a
cut-off rather than work the whole file. This is also the argument for using the score as a filter on the existing base rather than as a replacement for
campaign judgement.

### 4.4 What drives the score, with a warning

The largest positive logistic coefficients are `month_mar` (+1.292) and `cons.price.idx` (+1.119); the largest
negative are `emp.var.rate` (−2.258) and `month_jun` (−0.798) (`docs/model_comparison.md`, "Feature importance and
interpretation"). Permutation importance on the test set puts `emp.var.rate` at 0.3815 ROC-AUC decrease, far ahead of
`cons.price.idx` (0.0542), `month` (0.0309) and `contact` (0.0231).

**What it means, and the warning.** `emp.var.rate` should not be presented to the marketing manager as "the thing to
change". It is an employment-variation index for the whole economy, it is strongly correlated with `euribor3m` and
`nr.employed`, and shuffling it breaks that cluster — which inflates its permutation score. It describes the climate
the campaign ran in, not anything the bank controls. The controllable drivers in the same table are `contact` and
`month`; the client-level drivers are the previous-outcome and segment rules in section 3.

### 4.5 The period split: the number that limits everything above

The 0.8001 AUC and the 3.22 lift come from a random 80/20 split of one 2008–2010 file, so the test set contains the
same years, the same economic climate and the same clients' period mix as the training set. Re-training the same lean
pipeline on 2008–2009 and testing on 2010 gives:

| Train | Test | ROC-AUC | Top-20% capture | Top-20% lift |
|---|---|---:|---:|---:|
| 2008–2009 | 2010 | 0.5988 | 25.91% | 1.29 |
| 2008 | 2009–2010 | 0.5065 | 28.48% | 1.42 |

Source: Appendix A, measured for this document with `scripts/time_split_check.py` on `data/processed/bank_model.csv`.

**What it means.** Inside one period the model ranks well; across a change of period it barely ranks at all. The
2010 test block converts at 52.14% overall against 4.84% in 2008, so the model is being asked to rank a population
whose base rate moved by a factor of ten. The honest conclusion for the marketing manager is:

- the 64.44% capture and 3.22 lift are **within-period results** — what the ranking achieves on a list drawn from the
  same campaign conditions the model learned;
- they are **not a forecast** for next quarter's campaign, and must not be quoted as one in the presentation;
- before the bank relies on the score in a new year, it has to re-train on recent data and re-measure the lift on a
  held-out later period, which is the standard monitoring any deployed model needs.

The same caveat applies to the lift table in 4.2 and the deciles in 4.3: they are the right evidence for "the ranking
carries real signal in this data" and the wrong evidence for "we will capture 64% of next year's subscribers".

---

## 5. Recommendations, in priority order

Each recommendation states the action, the evidence behind it, and how to check whether it worked. The order is by
expected benefit per unit of effort, not by the size of the number in the evidence.

### R1 — Rank the existing base with the Task 5 model before any campaign

- **Action.** Score every client in the bank's records with the lean Logistic Regression model, sort descending, and
  call in that order up to a cut-off chosen by calling capacity. Export the score with the campaign list so the
  calling floor works one list, not two.
- **Evidence.** Top 20% of the scored list captures 64.44% of subscribers, lift 3.22; top 10% captures 44.72%
  (`docs/model_comparison.md`). Deciles 3 to 10 — 80% of the list — all convert below the base rate (section 4.3).
- **Effect.** Reaching 598 subscribers needs 1,648 calls with the ranking against about 5,307 calls without it
  (section 6).
- **Check.** Record the realised conversion rate of each decile in the next campaign and compare it with 50.36%,
  22.21%, 9.72% … If the top decile does not beat the base rate, the model has drifted and must be re-trained.
- **Caveat.** Within-period result; see 4.5.

### R2 — Start every campaign with the previous-success list

- **Action.** Make `poutcome = success` the first block of every campaign, then the `previously_contacted` block, then
  the model-ranked remainder.
- **Evidence.** 65.11% conversion for previous success against 8.83% for never-called; those 1,373 clients are 3.33%
  of the file and 19.27% of all subscriptions (`docs/eda_insights.md`, Finding 2). Retired × success 74.05%, student ×
  success 71.19% (`docs/model_comparison.md`).
- **Effect.** The first block of calls converts at 5.8 times the file average, and 7.4 times the rate for clients the
  bank has never called, with no modelling effort and no new data.
- **Check.** Compare the block's realised rate with 65.11%; watch for fatigue if the same clients are called every
  campaign.

### R3 — Move contact to cellular wherever the client allows it

- **Action.** For clients reachable on a mobile number, make cellular the default channel; treat telephone-only
  clients as a separate, lower-priority list with its own script and expectations.
- **Evidence.** 14.74% cellular against 5.23% telephone; 6.78 calls per subscriber against 19.11
  (`docs/eda_insights.md`, Finding 3).
- **Effect.** A telephone call costs about 2.8 times as many attempts per subscription as a cellular call, so
  shifting volume to mobile is the largest efficiency gain available per call.
- **Check.** Compare the realised rate of the two channels in the next campaign. If telephone stays near 5% with a
  mobile alternative offered, drop the telephone-only list.
- **Caveat.** Part of the gap is client mix, not the channel; the claim is about efficiency, not causation.

### R4 — Cap repeat attempts at three or four, with model-scored exceptions

- **Action.** Stop calling a client after the third or fourth attempt in a campaign unless the model score is in the
  top decile. Reallocate the freed calling time to the next block of the ranked list.
- **Evidence.** 13.04% on the first contact, 11.22% on contacts 2–3, 7.27% at 4+; 13.75 calls per subscriber in the
  4+ bucket against 7.67 on the first contact (`docs/eda_insights.md`, Finding 6).
- **Effect.** The 4+ bucket is 18.54% of calls for 11.96% of subscriptions. Capping it returns roughly one call in
  five to the campaign without touching the clients who matter most.
- **Caveat on the count.** 18.54% is the share of *rows* whose `campaign` value is 4 or more. Counted as attempts,
  the calls after the third are 26.52% of all attempts (28,043 of 105,735, computed from the `campaign` column of
  `data/processed/bank_clean.csv`), because each of those rows carries several attempts. This document keeps the
  assignment's definition — one row is one call — so every rate stays on rows; a calling floor sizing its capacity
  should use the attempt share.
- **Check.** Track subscribers lost from the capped bucket against calls saved; if the model's top-decile exceptions
  hold up, tighten the cap for the rest of the list.

### R5 — Plan capacity around the interest-rate climate, and test calendar timing instead of assuming it

- **Action.** Do not schedule campaigns on a seasonality belief. Run a controlled test of the March/September/October
  blocks against May, and scale calling capacity with the rate environment rather than the calendar.
- **Evidence.** Monthly rates run 6.44% (May) to 50.55% (March) but the four high months are 4.89% of the file; year
  rates run 4.84% (2008) to 52.14% (2010); low Euribor 24.46% against high 4.80% (`docs/eda_insights.md`, Finding 7).
- **Effect.** If the calendar effect is real it is worth a capacity shift; if it is the rate environment, the bank
  avoids staffing a campaign in the wrong quarter. The test is the cheap way to find out which.
- **Check.** The test's conversion difference, measured on comparable client mixes. Note there is no January or
  February data, so the test cannot cover the whole year.

### R6 — Use the small high-rate segments as a test budget, not a campaign

- **Action.** Allocate a bounded test to 66+, students and retired clients, and to single clients as a supporting
  overlay, instead of redirecting the national campaign to them.
- **Evidence.** 66+ 46.93% on 618 calls; students 31.43% on 875; retired 25.26% on 1,718; single 14.01% against
  married 10.17% (`docs/eda_insights.md`, Findings 4 and 5 and "Other patterns checked").
- **Effect.** These groups are 1.50%–6.3% of the file, so the absolute number of extra subscriptions is small, but
  the rate per call is the highest in the data and the segments are easy to select.
- **Check.** Realised rate against the observed one, with the sample size in view: 290 subscribers behind the 66+ rate
  and 275 behind the student rate.

### R7 — Start recording cost per call and value per deposit

- **Action.** Add a cost per completed call and a value or margin per term deposit to the campaign records, so the
  next version of this analysis can report profit, not just conversion.
- **Evidence.** The dataset has no cost or revenue column (`docs/eda_insights.md`, Limitations), which is why section
  6 has to be expressed in calls and subscribers with the money left as a formula.
- **Effect.** It converts every recommendation above from a rate argument into a budget argument, which is the
  language a marketing manager is measured in.

---

## 6. Expected value and impact

The data contains no cost per call and no revenue per deposit (`docs/eda_insights.md`, Limitations), so the impact is
stated in the two units the data does support — calls and subscribers — with the money left as a formula the bank can
fill in.

### 6.1 Calls needed for the same subscribers

On the 8,236-call test set (928 subscribers, 11.27%):

| Approach | Calls used | Subscribers reached | Calls a random list would need for the same subscribers |
|---|---:|---:|---:|
| Top 10% of the ranking | 824 | 415 | 3,683 |
| Top 20% of the ranking | 1,648 | 598 | 5,307 |
| Top 30% of the ranking | 2,471 | 678 | 6,017 |

Source: `data/processed/model_predictions.csv`; the last column divides subscribers by the 11.27% test base rate.

**Reading.** Calling the top 20% of a scored list reaches 598 of 928 subscribers with 1,648 calls. A list with no
ranking needs about 5,307 calls to reach the same 598 people. That is 3,659 calls, 69% of the effort, freed for the
next block of the campaign — inside the period the model was measured on (4.5).

### 6.2 Per 1,000 calls

| Approach | Subscribers per 1,000 calls |
|---|---:|
| No ranking (file base rate) | 113 |
| Top decile of the ranking | 504 |
| Second decile | 222 |

Source: section 4.3.

### 6.3 The money, as a formula

`Value = Subscribers × V − Calls × C`

where `V` is the margin the bank earns on one term deposit over its life and `C` is the cost of one completed call.
Both are inputs the bank must supply.

Worked example, to show the shape and not as a claim about the bank's economics: at `C` = €10 per completed call, the
top-20% approach spends €16,480 to reach 598 subscribers, and an unranked list spends €53,070 to reach the same 598.
The difference is €36,590 per campaign block, before any deposit value is counted.

### 6.4 What cannot be claimed

No figure in this section is a forecast of a future campaign. The capture rates are within-period, the 2010 test in
Appendix A shows how far they can fall when the period changes, and the money example uses assumed costs. The
defensible claims are the relative ones: ranking beats not ranking, previous success beats a cold list, cellular beats
telephone, and three attempts beat four.

---

## 7. Limitations and risks

1. **The data is old.** May 2008 – November 2010, during and after the financial crisis, when Euribor moved from about
   5.0% to about 0.63%–1.3% (`docs/01_quality_issues.md`, section 4). Rates, channel preferences and product design
   have all changed since. Every rate in this document describes that period.
2. **One bank, one country, one product.** A single Portuguese bank's term-deposit telemarketing. The findings are a
   starting hypothesis for another bank, not a transferable benchmark.
3. **`unknown` is information, not noise.** 10,700 rows (25.98%) of the raw 41,188-row file carry at least one
   `unknown` value, so the shares below are quoted on the raw file before the 12 duplicates were dropped
   (`docs/01_quality_issues.md`, section 3.1). They were kept as their own category because they convert differently:
   `default = unknown` at 5.15% against
   12.88% for `no`, `education = unknown` at 14.50% against 11.12% known. Treating them as missing and imputing would
   have thrown away a real signal, and reading them as "the client refused to answer" is an assumption about how the
   field was captured.
4. **Class imbalance.** 7.88 : 1 against subscribers. Accuracy is meaningless here (a model that predicts "no" always
   scores 88.73%); every metric quoted is ROC-AUC, recall, precision or lift. The models use
   `class_weight="balanced"` and the classification threshold is still the estimator's default, so precision and
   recall are not tuned to any real call budget — that tuning belongs to whoever runs the campaign.
5. **Correlation, not causation.** Nothing here is an experiment. `contact`, `month`, `campaign` and the economic
   indicators are all chosen by the bank or by the calendar, and the clients in each group differ in ways the file
   does not record. The strongest single coefficient in the model is an economic index the bank cannot influence.
6. **`duration` is excluded, deliberately.** It correlates 0.405 with the target and separates the outcomes more than
   any other numeric variable (median 449 s against 164 s), and it is unknown until the call ends. Keeping it would
   produce a model that cannot be used before dialling.
7. **Model uncertainty.** Cross-validated ROC-AUC is 0.7908 ± 0.0076, so the 0.8001 point estimate carries roughly a
   one-point band. Permutation importance for `emp.var.rate` is inflated by collinearity with `euribor3m` and
   `nr.employed` and should not be read as "this is the driver". Re-trained on 2008–2009 and tested on 2010 the same
   model scores ROC-AUC 0.5988 (Appendix A), so the ranking is a within-period tool and needs re-training and
   monitoring before it is used in a new period.
8. **Rows are calls, not clients.** There is no client identifier (`docs/01_quality_issues.md`, section 1), so repeat
   contacts cannot be linked, the same person may appear several times, and a "rate" is a rate per call. Capping
   attempts (R4) is a rule on calls, and the bank should apply it per client on its own side.
9. **No cost or revenue data**, so no profit figure can be computed from the file (section 6).
10. **Small segments are fragile.** The 66+ rate (46.93%) rests on 290 subscribers and 618 calls, the student rate
    (31.43%) on 275; several combined segments in `docs/model_comparison.md` hold 118–211 clients. Treat them as
    tests, not as firm expectations.
11. **The dashboard has no model page yet.** The five pages in `dashboard/` cover the descriptive analysis; there is
    no ROC curve, lift or gain chart or scored-list view. The model numbers in section 4 are documented in
    `docs/model_comparison.md` and this file, and the presentation will need that page (or these tables) to show them.

---

## 8. Number reconciliation across the notebook, the documents and the dashboard

Every figure in this document was checked against the file it is attributed to, and the EDA figures were re-computed
from `data/processed/bank_clean.csv` before publication. The two sources agree: 41,176 calls, 4,639 subscribers,
11.27%; `poutcome` 65.11% / 14.23% / 8.83%; `contact` 14.74% / 5.23%; campaign buckets 13.04% / 11.22% / 7.27%;
marital 14.01% / 10.32% / 10.17%; job 31.43% / 25.26% / 6.90%.

The dashboard's cards and slices agree with these figures: 41K calls, 5K subscriptions, 11.27% and 258.32 s on the
overview page, and the segment pages reproduce the rates above.

One point to fix in the Task 6 report, cosmetic and outside this task's files:

- **The education chart plots `illiterate` at 22.22%** on 18 calls. The Task 4 figure deliberately leaves it out
  (`docs/eda_insights.md`, "Other patterns checked"); the dashboard keeps it, so the two visuals rank the education
  groups differently at the top. Either annotate the 18 calls on the dashboard or drop the bar.

---

## 9. Sources

| Claim | File |
|---|---|
| Row counts, target rate, preparation steps, derived columns | `docs/02_prep_log.md` |
| Data quality, `unknown` rates, leakage evidence, scope | `docs/01_quality_issues.md` |
| Every EDA rate and its caveat, figures list | `docs/eda_insights.md`, `figures/` |
| Segments, feature-set sensitivity, metrics, lift, importance | `docs/model_comparison.md` |
| Final model metrics per model | `data/processed/model_comparison.csv` |
| Scored test set, deciles and capture | `data/processed/model_predictions.csv` |
| Dashboard measures, columns, pages | `dashboard/dax_measures.md`, `dashboard/README.md` |
| Dashboard visuals | `dashboard/screenshots/` |
| Period-split check | Appendix A, `scripts/time_split_check.py` |

---

## Appendix A — Period-split check (2008–2009 train, 2010 test)

**Question.** The Task 5 figures come from a random 80/20 split of one 2008–2010 file. Does the ranking still work
when the model is trained on the early years and scored on a later one?

**Method.** `scripts/time_split_check.py`, run on `data/processed/bank_model.csv`. The pipeline is the same one as
`notebooks/04_modeling.ipynb`: the lean feature set (all columns except `campaign_year`, `age_group`,
`campaign_bucket`, `quarter`, `season`, `euribor_level`, `has_any_loan`, `previously_contacted`), median imputation and
standard scaling for numeric columns, most-frequent imputation and one-hot encoding for categorical columns,
`LogisticRegression(max_iter=2000, class_weight="balanced", random_state=42)`. Only the split changes: train on
`campaign_year` 2008 and 2009, test on 2010. The script also reproduces the notebook's random split as a control.

**Results.**

| Split | Train rows | Test rows | Test subscribers | Test rate | ROC-AUC | Top-20% capture | Top-20% lift |
|---|---:|---:|---:|---:|---:|---:|---:|
| Random 80/20, stratified, `random_state=42` (control) | 32,940 | 8,236 | 928 | 11.27% | 0.8001 | 64.44% | 3.22 |
| Train 2008–2009, test 2010 | 39,118 | 2,058 | 1,073 | 52.14% | 0.5988 | 25.91% | 1.29 |
| Train 2008, test 2009–2010 | 27,682 | 13,494 | 3,300 | 24.46% | 0.5065 | 28.48% | 1.42 |

The control row reproduces the published 0.8001 / 64.44% / 3.22 exactly, which is what makes the other two rows
comparable: same pipeline, same features, different split.

**Conclusion.** The 0.80 ROC-AUC and the 3.22 lift are within-period results. Across a change of period the model's
discrimination falls to about 0.60, and the 2008-only model has essentially no discrimination left on 2009–2010. The
main reason is visible in the data: the 2010 test block converts at 52.14% against 4.84% in 2008
(`docs/eda_insights.md`, Finding 7), a base-rate shift no client-level model can absorb. Any campaign use of the
score needs re-training on recent data and a fresh held-out measurement, and the presentation should quote the lift
as what the ranking achieved in this dataset, not as an expected capture rate for a future campaign.
