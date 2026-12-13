# Machine learning basics

## Key ideas
Supervised learning learns from labelled examples: regression predicts numbers (house price) and classification predicts categories (churn yes/no).
Always split data into train and test sets (or use cross-validation) so you measure performance on unseen data. Overfitting means great training scores but poor test scores.
Metrics: RMSE/MAE for regression; accuracy, precision, recall and F1 for classification, where recall matters when missing a positive is costly (fraud). In scikit-learn, use pipelines so preprocessing is fitted only on training data, which avoids leakage.

## Telugu summary (romanised)
Regression numbers predict chestundi, classification categories. Train/test split tappakunda cheyyali. Overfitting ante train lo baaga, test lo worst. Fraud lanti cases lo recall important.
