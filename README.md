# Perishable Inventory & Demand Forecasting System

## 1. Project Overview

The **Perishable Inventory & Demand Forecasting System** is a machine learning project that forecasts weekly meal demand for fulfilment centres and provides a basic inventory replenishment recommendation.

The project uses historical demand patterns and fulfilment-centre and meal attributes to predict future demand. Forecasts can then be used alongside current stock and safety-stock inputs to calculate a suggested replenishment quantity.

## 2. Business Problem

Accurate demand forecasting helps businesses make better inventory-planning decisions.

Overestimating demand can contribute to excess inventory, while underestimating demand can increase the risk of insufficient stock.

This project aims to:
- Forecast future demand for meal-centre combinations.
- Evaluate model performance using chronological data splitting.
- Generate recursive multi-week forecasts.
- Provide a basic replenishment recommendation using predicted demand and user-supplied inventory values.

## 3. Dataset

The project uses the Food Demand Forecasting dataset from the Analytics Vidhya challenge.

---------------------------------------------------------------------------------------|
Dataset	                     Description                                               |
---------------------------------------------------------------------------------------|
train.csv            	      Historical weekly meal demand and pricing information      |
meal_info.csv	              Meal categories and cuisines                               |
fulfilment_center_info.csv	Fulfilment-centre location and operational attributes      |
---------------------------------------------------------------------------------------|

Dataset overview:
- 456,548 historical records
- 77 fulfilment centres
- 51 meals
- 145 weeks of historical data

->Important limitation: The dataset does not contain actual inventory levels, expiry dates, wastage records, stockout labels, or supplier lead times.

Therefore, the project forecasts demand and calculates replenishment using supplied inventory assumptions. It does not claim to measure actual food wastage or stockout reduction.

## 4. Technology Stack

- **Python**           – Core programming
- **Pandas & NumPy**   – Data preparation and feature engineering
- **Scikit-learn**     – Machine learning pipeline and Random Forest model
- **Joblib**           – Model persistence
- **FastAPI**          – Prediction and inventory recommendation API
- **Uvicorn**          – API server
- **Jupyter Notebook** – Data analysis, model training and evaluation

## 5. Project Workflow

1. Data inspection and exploratory analysis.
2. Merging meal and fulfilment-centre information.
3. Filtering centre-meal combinations with sufficient historical observations.
4. Creating calendar-aware lag and rolling-average features.
5. Splitting data chronologically into training, validation and test sets.
6. Training a Random Forest regression model.
7. Evaluating the model against a Dummy Regressor baseline.
8. Generating recursive forecasts for future weeks.
9. Performing a historical recursive backtest.
10. Saving the trained model and exposing functionality through FastAPI.

## 6. Feature Engineering

The model uses historical demand features:

- lag_1, lag_2, lag_3, lag_4
- rolling_avg_3
- rolling_avg_4

It also uses meal and fulfilment-centre attributes:

- Meal category and cuisine
- Centre type
- City code and region code
- Operational area

The rolling averages use previous weeks only, excluding the current prediction week.

## 7. Model Development

**Algorithm:** Random Forest Regressor

A scikit-learn Pipeline combines categorical preprocessing, one-hot encoding and the regression model.

**Chronological data split:**

------------------------|
Dataset        Weeks    |
------------------------|
Training       5–125    |
Validation     126–135  |
Testing        136–145  |
------------------------|



NOTE :Chronological splitting preserves the time order and avoids training on future observations when evaluating earlier periods.

## 8. Model Evaluation

### One-step test evaluation

| Metric | Random Forest | Dummy Baseline |

| MAE    |   83.62       |    212.13      |
| RMSE   |   135.44      |    290.07      |

The Random Forest model achieved approximately:
- 60.59% lower MAE
- 53.31% lower RMSE

compared with the Dummy Regressor baseline on the same test set.

### Recursive backtesting

A separate historical recursive backtest evaluated multi-week forecasting behaviour.

| Metric         | Result |

| Recursive MAE  | 140.98 |
| Recursive RMSE | 222.02 |

The recursive backtest uses previous model predictions as inputs for subsequent forecast weeks. Its metrics are not directly comparable to the one-step test metrics because the evaluation procedures differ.

## 9. Future Demand Forecasting

The trained model generates recursive forecasts for up to 10 future weeks.

- Forecast period: Weeks 146–155
- Forecast combinations: 2,812
- Total generated forecasts: 28,120

Predictions are fed back into the historical demand sequence to calculate subsequent weeks' lag and rolling-average features.

## 10. FastAPI Endpoints

The project exposes the following endpoints:

| Method |    Endpoint  | Purpose |

| GET    | `/health`    | Check API and model status |
| GET    | `/model-info`| View model information and metrics |
| GET    | `/centers`   | Retrieve fulfilment-centre information |
| GET    | `/meals`     | Retrieve meal categories and cuisines |
| POST   | `/forecast`  | Generate recursive demand forecasts |
| POST   | `/inventory/recommendation` | Calculate replenishment quantity |

### Example forecast request

json
{
  "center_id": 10,
  "meal_id": 1062,
  "horizon": 10
}


### Example inventory recommendation request

json
{
  "predicted_demand": 1000,
  "current_stock": 700,
  "safety_stock": 100
}

The API returns a recommended replenishment quantity of 400 units.

### API Documentation

Interactive API documentation is available through FastAPI Swagger UI:

`http://127.0.0.1:8000/docs`

## 11. Running the Project

Clone the repository:

```bash
git clone https://github.com/SabeerKhan03/Perishable-Inventory-Demand-Forecasting.git
cd Perishable-Inventory-Demand-Forecasting
```

Create and activate a virtual environment on Windows:

```bash
python -m venv .venv
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the API:


python -m uvicorn api.main:app --reload


Open the documentation:

`http://127.0.0.1:8000/docs`

Ensure the dataset files and trained model are placed in their expected project directories before starting the API.

## 12. Limitations

- The dataset does not include real inventory or expiry information.
- Replenishment recommendations use user-supplied current stock and safety stock.
- The model predicts demand from historical patterns and available attributes.
- Recursive forecasts can accumulate prediction errors over multiple weeks.
- The model has not been validated in a live business environment.

## 13. Future Improvements

- Integrate real-time inventory and stock movement data.
- Incorporate expiry dates and supplier lead times.
- Develop a business-facing dashboard for demand and inventory KPIs.
- Evaluate additional forecasting algorithms.
- Improve replenishment recommendations using actual operational constraints.

---

**Project:** Perishable Inventory & Demand Forecasting System  
**Focus:** Machine Learning, Demand Forecasting, Inventory Planning and API Development