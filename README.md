# AutoVista - Car Resale Price Intelligence (Streamlit)

Animated, multi-page Streamlit app for the *Car Resale Price Prediction* ML project.

## Run
```bash
pip install -r requirements.txt
streamlit run app.py
```
First launch trains the models (~1 minute) and saves them to `models/bundle.joblib`; later launches are instant.
If scikit-learn's version changes, the models are retrained automatically.

## Structure
```
app.py                    entry point: config, CSS, sidebar navigation, router
data/car_resale_prices.csv
models/                   saved models (auto-created)
pages_/                   landing_page, overview, market_analysis, brand_explorer, car_segments, model_performance, price_predictor
components/               animations (SVG cars, street scene), kpi_cards, charts, styles
utils/                    data_loader (notebook cleaning), model (pipelines), clustering (K-Means), helpers
```
Cleaning, features and model settings mirror `ML-PRO_CAR_RESALE_v4.ipynb`
(RF R² 0.890, MAE ~₹121k; Ridge + model-name words MAE ~₹118k; best classifier SVM + words, accuracy 0.907 vs 0.349 baseline; K-Means with k=3).
Animations use inline SVG/CSS only (Google Fonts optional, with fallbacks) and respect `prefers-reduced-motion`.
