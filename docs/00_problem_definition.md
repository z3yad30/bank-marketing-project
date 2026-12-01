# Problem Definition

## 1. Business problem

A Portuguese bank runs telemarketing campaigns to sell term deposits. Only about 11% of the calls
end with a subscription, so most call time, agent effort and campaign budget produce no result.
The bank needs to know which clients are most likely to subscribe, and when and how often they
should be contacted.

**Target stakeholder:** the bank's marketing / campaign manager, who decides which clients to call,
in which period, and how many contact attempts to allow.

**Why it is valuable:** targeting the right clients at the right time raises the conversion rate,
reduces wasted calls and cost per subscription, and avoids annoying clients who are unlikely to
subscribe.

## 2. Analytical questions

1. What is the overall conversion rate, and how does it differ across client segments (job, age group, education, marital status)?
2. Do timing and channel matter (month, day of week, contact type: cellular or telephone)?
3. How does the number of contacts in a campaign relate to the chance of subscription?
4. Does a previous campaign outcome (poutcome) predict the current outcome?
5. Is the economic context (euribor3m, employment indicators, consumer indices) related to conversion?
6. Can we predict which clients are likely to subscribe using only information known BEFORE the call, and how much better is this than random calling?

## 3. Objectives

- Describe and quantify conversion across segments, timing and campaign intensity.
- Identify the highest-converting customer segments.
- Build and validate a model that ranks clients by likelihood to subscribe.
- Deliver an interactive dashboard and prioritized, data-supported recommendations.

## 4. Scope

**In scope:** the dataset `bank-additional-full.csv` (about 41,188 calls, 21 columns, May 2008 to November 2010); descriptive analysis, segmentation, predictive modeling, dashboard, final report.

**Out of scope:** costs and revenue per call (not in the data), real-time deployment of the model, causal claims.

## 5. Assumptions

- Each row is one marketing call (the unit of analysis); the data has no client ID, so repeated clients cannot be tracked.
- The value `unknown` in categorical columns means the information was not recorded. It is treated as a category or imputed, with the decision documented.
- `pdays = 999` means the client was not contacted in a previous campaign.
- The 2008-2010 patterns are assumed to be informative for current campaign planning.

## 6. Constraints and limitations

- Data from one bank and one period (including the financial crisis), so results may not generalize.
- `duration` (call length) is only known after the call ends. Using it to predict the outcome is data leakage, so it is excluded from the predictive model.
- Strong class imbalance (about 89% no and 11% yes).
- No cost data, so financial impact can only be estimated indirectly.
- Results show association, not causation.

## 7. Success criteria and KPIs

| KPI | Definition | Used for |
|---|---|---|
| Overall conversion rate | subscribers / total calls | Baseline for all comparisons |
| Segment conversion rate | conversion rate within each segment | Finding priority segments |
| Calls per subscriber | total calls / subscribers | Campaign efficiency |
| ROC-AUC | model ranking quality | Model validation |
| Recall and precision (class yes) | share of subscribers found / share of predicted yes that are correct | Model validation |
| Lift in top 20% | conversion in the top 20% scored clients / overall conversion | Business value of the model |

The project is successful if it answers questions 1 to 6 with supporting evidence, the model clearly
beats random targeting on a held-out test set, and the recommendations are prioritized and
supported by the data.
