# 📊 Sales Prediction AI — Complete ML Project

> Business Sales Prediction using XGBoost + Streamlit Dashboard

---

## 🗂️ Project Structure

```
sales_prediction/
├── app.py                  ← Streamlit dashboard (main app)
├── training.ipynb          ← Full ML training notebook (EDA → Model → Export)
├── requirements.txt        ← Python dependencies
├── data/
│   └── sales.csv           ← Raw sales dataset
└── models/
    ├── sales_model.pkl     ← Trained XGBoost model
    ├── feature_columns.json← Feature alignment for predictions
    └── metadata.json       ← Category options + model metrics
```

---

## 🚀 Setup & Run

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Train the model (first time only)
Open and run `training.ipynb` top-to-bottom.  
This saves the model files into `models/`.

### 3. Launch the Streamlit app
```bash
streamlit run app.py
```

---

## 🧠 ML Pipeline

| Step | Description |
|------|-------------|
| **Data Cleaning** | Column standardization, datetime parsing |
| **Feature Engineering** | Year/Month/Quarter/Weekend, Ship days |
| **Target Transform** | `log1p(sales)` to reduce skew |
| **Encoding** | One-hot encode Category, Sub-Category, Region, Segment |
| **Model** | XGBoost Regressor (200 trees, depth=6, lr=0.05) |
| **Evaluation** | MAE, RMSE, R² on 20% hold-out test set |

---

## 📱 Dashboard Features

- **Analytics Tab** — Interactive charts: monthly trend, region pie, heatmap, sub-category bars
- **Predict Tab** — Real-time prediction with confidence range + gauge chart
- **Data Explorer** — Search, filter, sort and download data
- **Model Info** — Algorithm details, metrics, dataset summary

---

## 📦 Dataset Columns

| Column | Description |
|--------|-------------|
| Order Date | Date order was placed |
| Category | Furniture / Office Supplies / Technology |
| Sub-Category | 17 types (Phones, Chairs, etc.) |
| Region | East / West / Central / South |
| Segment | Consumer / Corporate / Home Office |
| Sales | Target variable (in USD) |
