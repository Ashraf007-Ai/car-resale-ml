# Car Resale Price Prediction

Machine learning project on used-car data. We predict the resale price in two ways and we also group the cars with K-Means.

## What is inside
- **Data cleaning:** remove duplicates, clean the price, year, engine, kilometers, power, mileage and body type, and extract the brand.
- **Regression:** predict the real price with Linear Regression, Decision Tree, Random Forest and Ridge.
- **Classification:** predict the price class (low, medium, large) with kNN, Decision Tree, Random Forest and SVM.
- **K-Means:** group the cars without using the price and compare the groups with the price classes.

## Main results (test set)
| Task | Best model | Result |
|---|---|---|
| Regression (R2) | Random Forest | 0.890 (MAE 121,286 rupees) |
| Regression (MAE) | Ridge with model-name words | 117,965 rupees (R2 0.857) |
| Classification | SVM with model-name words | accuracy 0.907, macro F1 0.906 (baseline 0.349) |

Two ideas gave the biggest improvement: the log of the price and the model family (R2 of Linear Regression: 0.693, then 0.803, then 0.849). For classification, the words of the model name (like Alpha or VXI) helped the most.

## Files
- `car_resale_ml.ipynb`: the full notebook.
- `car_resale_prices.csv`: the data.
- `requirements.txt`: the Python libraries.

## How to run
```bash
pip install -r requirements.txt
jupyter notebook car_resale_ml.ipynb
```
Keep the CSV file in the same folder as the notebook. Some cells (grid search and cross-validation) take about one to two minutes each.
