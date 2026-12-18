# API Documentation

## Perishable Inventory & Demand Forecasting System

A REST API built with FastAPI to generate recursive weekly demand forecasts and calculate simplified inventory replenishment recommendations.

## 1. Technology Stack

- Python
- FastAPI
- Scikit-learn
- Pandas and NumPy
- Joblib
- Uvicorn
- Pydantic

## 2. Running the API

Run the following command from the project root directory:

```bash
python -m uvicorn api.main:app --reload
```

The API will be available at:

`http://127.0.0.1:8000`

## 3. Interactive API Documentation

FastAPI automatically generates interactive API documentation.

| Documentation | URL |
|---|---|
| Swagger UI | http://127.0.0.1:8000/docs |
| ReDoc | http://127.0.0.1:8000/redoc |
| OpenAPI JSON | http://127.0.0.1:8000/openapi.json |

Use Swagger UI to inspect endpoints, submit requests, and examine responses.

## 4. API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Checks API and data availability |
| GET | `/model-info` | Returns model details and evaluation metrics |
| GET | `/centers` | Lists available distribution centres |
| GET | `/meals` | Lists available meals |
| POST | `/forecast` | Generates recursive demand forecasts |
| POST | `/inventory/recommendation` | Calculates replenishment recommendations |

## 5. Endpoint Details

### 5.1 Health Check

**GET `/health`**

Checks whether the API and required data are loaded.

Example response:

```json
{
  "status": "healthy",
  "model_loaded": true,
  "historical_data_loaded": true
}
```

### 5.2 Model Information

**GET `/model-info`**

Returns the model type, prediction target, maximum forecast horizon, and evaluation metrics.

Example response:

```json
{
  "model": "Random Forest Regressor",
  "target": "num_orders",
  "maximum_forecast_horizon": 10,
  "test_mae": 83.62,
  "test_rmse": 135.44,
  "recursive_backtest_mae": 140.98,
  "recursive_backtest_rmse": 222.02
}
```

### 5.3 Retrieve Distribution Centres

**GET `/centers`**

Returns the available distribution centres and their metadata.

The response includes:
- `center_id`
- `city_code`
- `region_code`
- `center_type`
- `op_area`

### 5.4 Retrieve Meals

**GET `/meals`**

Returns the available meals and their metadata.

The response includes:
- `meal_id`
- `category`
- `cuisine`

### 5.5 Demand Forecasting

**POST `/forecast`**

Generates recursive weekly demand forecasts for a selected centre-meal combination.

**Request body:**

```json
{
  "center_id": 10,
  "meal_id": 1062,
  "horizon": 5
}
```

**Request parameters:**

| Field | Type | Validation |
|---|---|---|
| `center_id` | Integer | Must identify an available centre |
| `meal_id` | Integer | Must identify an available meal |
| `horizon` | Integer | Minimum 1, maximum 10 |

**Example response:**

```json
{
  "center_id": 10,
  "meal_id": 1062,
  "forecast_horizon": 5,
  "forecasts": [
    {
      "week": 146,
      "predicted_orders": 250.45
    },
    {
      "week": 147,
      "predicted_orders": 263.12
    }
  ]
}
```

*Illustrative response showing the structure; forecast values depend on the selected combination and model.*

**Forecasting approach:**

1. Retrieves the historical demand for the selected centre-meal combination.
2. Constructs lag and rolling-average features.
3. Generates a prediction using the trained Random Forest model.
4. Uses the predicted demand as historical input for the next forecast step.
5. Repeats the process for the requested forecast horizon.

**Possible errors:**

- `404 Not Found`: Centre-meal metadata or historical demand is unavailable.
- `422 Unprocessable Entity`: Invalid request values or insufficient consecutive historical data.

### 5.6 Inventory Recommendation

**POST `/inventory/recommendation`**

Calculates a simplified replenishment quantity using predicted demand, current stock, and safety stock.

**Request body:**

```json
{
  "predicted_demand": 250,
  "current_stock": 180,
  "safety_stock": 30
}
```

**Request parameters:**

| Field | Type | Validation |
|---|---|---|
| `predicted_demand` | Float | Must be non-negative |
| `current_stock` | Float | Must be non-negative |
| `safety_stock` | Float | Must be non-negative |

**Calculation:**

```text
Required Stock = Predicted Demand + Safety Stock

Replenishment Quantity =
max(0, Required Stock - Current Stock)
```

**Example response:**

```json
{
  "predicted_demand": 250,
  "current_stock": 180,
  "safety_stock": 30,
  "recommended_replenishment": 100.0
}
```

The recommendation represents the additional quantity required to meet the calculated stock requirement.

## 6. Testing the API

1. Start the API using Uvicorn.
2. Open `http://127.0.0.1:8000/docs`.
3. Select an endpoint.
4. Click **Try it out**.
5. Enter the request body for POST endpoints.
6. Click **Execute**.
7. Review the HTTP status code and response.

## 7. Project Limitations

- Forecasts are based on historical demand patterns and the trained machine learning model.
- Recursive forecasting uses previous predictions as inputs for subsequent forecast steps.
- The source dataset does not contain actual stock-on-hand, expiry dates, supplier lead times, or measured food wastage.
- Inventory recommendations use a simplified stock calculation rather than an optimized replenishment algorithm.
- The API is intended for demonstration and analytical planning, not direct production inventory control.