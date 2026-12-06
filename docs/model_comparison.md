# Task 5: Customer Segmentation and Predictive Modeling

## 1. Objective

The objective of this task is to analyze bank customers, identify meaningful customer segments, and build predictive models to estimate whether a customer will subscribe to a term deposit.

The analysis uses the prepared dataset and the binary target variable `y_binary`, where 1 represents a subscription and 0 represents no subscription.

## 2. Customer Segmentation

Customer segmentation was performed using demographic and campaign-related variables to identify groups with different subscription behaviors.

The following variables were used:

- Age group
- Job
- Campaign contact frequency
- Loan status

Subscription rates were calculated for each group to compare their likelihood of subscribing to the term deposit.

### Segmentation Findings

The segmentation analysis compares subscription rates across the selected customer groups.

- **Age group:** [Add the age group with the highest subscription rate.]
- **Job category:** [Add the job category with the highest subscription rate.]
- **Campaign bucket:** [Add the campaign bucket with the highest subscription rate.]
- **Loan status:** [Add the loan status group with the highest subscription rate.]

These comparisons help identify customer segments that may be more responsive to the bank's marketing campaigns.

## 3. Predictive Models

Two classification algorithms were implemented and compared.

### Logistic Regression

Logistic Regression was selected as the baseline model because it is relatively simple and interpretable. It estimates the probability of a customer subscribing based on the available features.

Class weighting was used to help address the imbalance between subscribers and non-subscribers.

### Random Forest

Random Forest was selected as the second model because it combines multiple decision trees and can capture more complex relationships between customer characteristics and subscription behavior.

Both models were trained using the same training and testing split and preprocessing workflow.

## 4. Model Evaluation

The models were evaluated using accuracy, precision, recall, F1-score, and ROC-AUC.

| Metric | Logistic Regression | Random Forest |
|---|---:|---:|
| Accuracy | 0.828315 | 0.877246 |
| Precision | 0.356722 | 0.456085 |
| Recall | 0.651940 | 0.464440 |
| F1-score | 0.461128 | 0.460224 |
| ROC-AUC | 0.801775 | 0.783097 |

Random Forest achieved higher accuracy and precision. However, Logistic Regression achieved higher recall, F1-score, and ROC-AUC.

Since identifying potential subscribers is important for targeted marketing, recall is particularly relevant. Logistic Regression identified a larger proportion of actual subscribers, while maintaining a slightly better F1-score and ROC-AUC.

## 5. Cross-Validation

Five-fold stratified cross-validation was performed using the training dataset.

| Model | Mean ROC-AUC | Standard Deviation |
|---|---:|---:|
| Logistic Regression | 0.793341 | 0.008691 |
| Random Forest | 0.776666 | 0.007931 |

Logistic Regression achieved a higher mean cross-validation ROC-AUC of 0.7933 compared with 0.7767 for Random Forest.

Both models showed relatively low variation across the five folds, indicating consistent performance across the different validation splits.

## 6. Lift and Cumulative Gain

Lift and cumulative gain curves were generated using the predicted subscription probabilities.

Customers were ranked according to their predicted probability of subscribing.

Cumulative gain measures the proportion of actual subscribers captured when targeting a given percentage of customers. Lift compares the subscription rate within the selected group against the overall subscription rate.

These measures help evaluate the practical usefulness of the models for targeted marketing campaigns.

### Findings

[After reviewing the lift and cumulative gain plots, describe which model captures more subscribers among the highest-ranked customers.]

The curves provide an additional comparison of the models beyond the standard classification metrics and help assess their potential value for prioritizing marketing contacts.

## 7. Feature Importance

Random Forest feature importance was examined to identify the variables that contributed most to the model's predictions.

The five most important features were:

| Feature | Importance |
|---|---:|
| Age | 0.101884 |
| Euribor 3-month rate | 0.100271 |
| Number of employees | 0.047651 |
| Campaign contacts | 0.043060 |
| Employment variation rate | 0.031393 |

Age and the Euribor 3-month rate were the two most influential features in the Random Forest model.

Other relevant variables included campaign contact frequency, employment indicators, and economic conditions.

These results suggest that both customer characteristics and broader economic factors contribute to the model's subscription predictions.

Feature importance indicates the contribution of variables to the model's predictions; it does not establish a causal relationship with subscription behavior.

## 8. Final Model Selection

Logistic Regression was selected as the preferred model based on its higher ROC-AUC and cross-validation performance.

Although Random Forest achieved higher accuracy and precision, Logistic Regression achieved better recall, F1-score, and ROC-AUC.

For this marketing application, identifying a larger proportion of potential subscribers is important. Therefore, Logistic Regression provides a more suitable balance for the intended objective.

The selected model was used to generate predictions for the test dataset.

## 9. Output Files

The analysis produced the following outputs:

- `notebooks/04_modeling.ipynb`: Complete customer segmentation and predictive modeling workflow.
- `data/processed/model_predictions.csv`: Actual subscription values, predicted subscription values, and predicted probabilities for the test dataset.
- `data/processed/model_comparison.csv`: Performance comparison between Logistic Regression and Random Forest.
- `docs/model_comparison.md`: Documentation of the methodology, evaluation results, and findings.