# Task 5: Customer Segmentation and Predictive Modeling

## Objective and data

This analysis uses `data/processed/bank_model.csv` and the binary target
`y_binary` (1 = subscribed, 0 = did not subscribe). Call duration is excluded
because it is not known until after a marketing call and would leak future
information into a prospective score.

All model comparisons use the same stratified 80/20 train/test split with
`test_size=0.2` and `random_state=42`. Preprocessing is fitted within each
pipeline using training data only. The test set contains 8,236 customers and
928 subscribers.

## Customer segmentation

The original single-variable tables are retained. The highest observed rates
in those tables are:

| Variable | Highest-rate group | Customers | Subscriptions | Rate |
|---|---|---:|---:|---:|
| Age group | 66+ | 618 | 290 | 46.93% |
| Job | Student | 875 | 275 | 31.43% |
| Campaign bucket | 1 contact | 17,634 | 2,299 | 13.04% |
| Loan status (`has_any_loan`) | Yes | 24,128 | 2,781 | 11.53% |

Combined rule-based segments are grouped by `age_group × previously_contacted`
and `job × poutcome`. Only groups with at least 100 customers are eligible; the
tables show the ten highest subscription rates for each combination.

### Age group × previously contacted

| Age group | Previously contacted | Customers | Subscriptions | Rate |
|---|---:|---:|---:|---:|
| 66+ | 1 | 128 | 96 | 75.00% |
| 56–65 | 1 | 178 | 125 | 70.22% |
| 17–25 | 1 | 140 | 91 | 65.00% |
| 36–45 | 1 | 308 | 200 | 64.94% |
| 26–35 | 1 | 535 | 322 | 60.19% |
| 46–55 | 1 | 226 | 133 | 58.85% |
| 66+ | 0 | 490 | 194 | 39.59% |
| 17–25 | 0 | 1,525 | 258 | 16.92% |
| 56–65 | 0 | 2,785 | 326 | 11.71% |
| 26–35 | 0 | 14,309 | 1,418 | 9.91% |

### Job × previous campaign outcome

| Job | Previous outcome | Customers | Subscriptions | Rate |
|---|---|---:|---:|---:|
| Retired | Success | 158 | 117 | 74.05% |
| Student | Success | 118 | 84 | 71.19% |
| Technician | Success | 211 | 139 | 65.88% |
| Admin | Success | 447 | 292 | 65.32% |
| Blue-collar | Success | 119 | 59 | 49.58% |
| Retired | Failure | 230 | 63 | 27.39% |
| Student | Failure | 163 | 43 | 26.38% |
| Student | Nonexistent | 594 | 148 | 24.92% |
| Retired | Nonexistent | 1,330 | 254 | 19.10% |
| Technician | Failure | 618 | 110 | 17.80% |

These are unadjusted descriptive rates. The age 66+ group has only 618
customers overall, and several high-rate combined segments have between 118
and 211 customers. Their rates are less stable than those of larger groups.
The 100-customer threshold is a reporting rule, not a guarantee of statistical
precision; no causal or statistical-significance claim is implied.

## Feature-set sensitivity

Three feature sets were evaluated for both algorithms on the same split: all
predictors; all predictors except `campaign_year`; and a lean set excluding
`campaign_year`, `age_group`, `campaign_bucket`, `quarter`, `season`,
`euribor_level`, `has_any_loan`, and `previously_contacted`.

| Feature set | Logistic Regression ROC-AUC | Change vs full | Random Forest ROC-AUC | Change vs full |
|---|---:|---:|---:|---:|
| Full feature set | 0.801775 | 0.000000 | 0.783097 | 0.000000 |
| Without `campaign_year` | 0.801906 | +0.000131 | 0.784363 | +0.001266 |
| Lean feature set | 0.800140 | −0.001635 | 0.785095 | +0.001998 |

For both models, the absolute lean-set AUC change from the full set is below
0.005. The lean set is therefore used for both final models. The excluded
derived columns overlap with information represented by retained raw
predictors; this check measures predictive AUC change on this split, not
generalization to every population or future period.

## Model evaluation

The final models use the lean feature set. Logistic Regression uses
`class_weight="balanced"` and `max_iter=2000`; Random Forest uses 300 trees,
`class_weight="balanced"`, and `random_state=42`.

| Metric | Logistic Regression | Random Forest |
|---|---:|---:|
| Accuracy | 0.830500 | 0.875425 |
| Precision | 0.359544 | 0.449692 |
| Recall | 0.645474 | 0.471983 |
| F1-score | 0.461835 | 0.460568 |
| ROC-AUC | 0.800140 | 0.785095 |

Five-fold stratified cross-validation on the training data gave:

| Model | Mean ROC-AUC | Standard deviation |
|---|---:|---:|
| Logistic Regression | 0.790803 | 0.007552 |
| Random Forest | 0.777167 | 0.006357 |

Logistic Regression has the higher ROC-AUC, recall, and F1-score; Random Forest
has higher accuracy and precision. Logistic Regression is selected for the
prediction export because its ROC-AUC and subscriber recall are higher. The
classification threshold remains the estimator's default threshold; lift
results below instead rank test customers by predicted probability.

## Lift and subscriber capture

For each model, test customers are sorted by predicted subscription probability.
The top 10%, 20%, or 30% target counts are rounded up to whole customers.
“Subscribers captured” is the fraction of all test subscribers in that
targeted group. Lift is the targeted group's subscription rate divided by the
overall test subscription rate.

| Model | Targeted | Subscribers captured | Lift |
|---|---:|---:|---:|
| Logistic Regression | 10% | 44.72% | 4.47 |
| Logistic Regression | 20% | 64.44% | 3.22 |
| Logistic Regression | 30% | 73.06% | 2.44 |
| Random Forest | 10% | 42.24% | 4.22 |
| Random Forest | 20% | 61.64% | 3.08 |
| Random Forest | 30% | 70.58% | 2.35 |

These are held-out results at the specified targeting cutoffs. The exact values
depend on the test sample, score ordering, and rounding of the number targeted;
they are not estimates of guaranteed campaign response.

## Feature importance and interpretation

The Logistic Regression coefficient tables in the notebook report the 15
largest positive and 15 largest negative coefficients after preprocessing,
using the fitted transformer's `get_feature_names_out()`. Numeric inputs are
standardized and categorical inputs are one-hot encoded. The largest positive
coefficients include `month_mar` (+1.292) and `cons.price.idx` (+1.119); the
largest negative coefficients include `emp.var.rate` (−2.258) and `month_jun`
(−0.798). These are conditional log-odds associations under this encoding and
regularized model, not standalone causal effects.

For the final lean-set Random Forest, impurity importance ranks age (0.1433),
`euribor3m` (0.1278), campaign contacts (0.0793), and `nr.employed` (0.0500)
highest. Impurity importance reflects how the fitted trees split, and can be
biased toward features with many possible split points.

Permutation importance for the selected Logistic Regression model was computed
on the held-out test data with ROC-AUC scoring and 10 repeats. The largest mean
ROC-AUC decreases were `emp.var.rate` (0.3815; SD 0.0099),
`cons.price.idx` (0.0542; SD 0.0039), `month` (0.0309; SD 0.0033), and
`contact` (0.0231; SD 0.0036). This method assumes the held-out observations
represent the scoring population. Shuffling breaks relationships between
features; correlated predictors can mask or redistribute importance, so
permutation scores are not causal effects.

`campaign_year` was included in the full-set sensitivity analysis, but removed
from final models because omitting it changed ROC-AUC by only +0.000131 for
Logistic Regression and +0.001266 for Random Forest. It is consequently absent
from the final lean-set coefficient and importance tables.

All segment rates, model scores, coefficients, and importance values describe
associations in this dataset and model. They do not establish that any customer
attribute, campaign action, or economic measure causes a subscription.

## Output files

- `notebooks/04_modeling.ipynb`: executed segmentation, sensitivity, modeling,
  lift, and interpretation workflow.
- `data/processed/model_comparison.csv`: final test-set metrics for both models.
- `data/processed/model_predictions.csv`: original predictor columns, actual
  and predicted subscription, predicted probability, and `row_id` (the
  zero-based original row index in `bank_model.csv`).
