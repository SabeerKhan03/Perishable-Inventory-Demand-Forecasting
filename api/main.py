
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field


# --------------------------------------------------
# 1. LOAD MODEL AND DATA
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = BASE_DIR / "models" / "final_demand_model.joblib"
DATA_PATH = BASE_DIR / "data" / "raw"

model = joblib.load(MODEL_PATH)

historical_data = pd.read_csv(
    DATA_PATH / "train.csv"
)

meal_info = pd.read_csv(
    DATA_PATH / "meal_info.csv"
)

center_info = pd.read_csv(
    DATA_PATH / "fulfilment_center_info.csv"
)

# Combine static metadata
metadata = (
    meal_info
    .merge(center_info, how="cross")
)

# Keep historical demand
historical_data = historical_data[
    ["center_id", "meal_id", "week", "num_orders"]
].copy()

historical_data = historical_data.sort_values(
    ["center_id", "meal_id", "week"]
)

# Lookup historical demand by centre, meal and week
history_lookup = {
    (row.center_id, row.meal_id, row.week): row.num_orders
    for row in historical_data.itertuples(index=False)
}

LATEST_WEEK = int(historical_data["week"].max())


# --------------------------------------------------
# 2. INITIALIZE FASTAPI
# --------------------------------------------------

app = FastAPI(
    title="Perishable Inventory & Demand Forecasting API",
    description="Weekly demand forecasting and inventory recommendations.",
    version="1.0.0"
)


# --------------------------------------------------
# 3. REQUEST SCHEMAS
# --------------------------------------------------

class ForecastRequest(BaseModel):
    center_id: int
    meal_id: int
    horizon: int = Field(ge=1, le=10)


class InventoryRequest(BaseModel):
    predicted_demand: float = Field(ge=0)
    current_stock: float = Field(ge=0)
    safety_stock: float = Field(ge=0)


# --------------------------------------------------
# 4. HEALTH CHECK
# --------------------------------------------------

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "model_loaded": model is not None,
        "historical_data_loaded": not historical_data.empty
    }


# --------------------------------------------------
# 5. MODEL INFORMATION
# --------------------------------------------------

@app.get("/model-info")
def model_info():
    return {
        "model": "Random Forest Regressor",
        "target": "num_orders",
        "maximum_forecast_horizon": 10,
        "test_mae": 83.62,
        "test_rmse": 135.44,
        "recursive_backtest_mae": 140.98,
        "recursive_backtest_rmse": 222.02
    }




# --------------------------------------------------
# LIST AVAILABLE CENTRES
# --------------------------------------------------

@app.get("/centers")
def get_centers():

    centers = (
        center_info[
            [
                "center_id",
                "city_code",
                "region_code",
                "center_type",
                "op_area"
            ]
        ]
        .drop_duplicates()
        .sort_values("center_id")
    )

    return {
        "total_centers": len(centers),
        "centers": centers.to_dict(orient="records")
    }


# --------------------------------------------------
# LIST AVAILABLE MEALS
# --------------------------------------------------

@app.get("/meals")
def get_meals():

    meals = (
        meal_info[
            ["meal_id", "category", "cuisine"]
        ]
        .drop_duplicates()
        .sort_values("meal_id")
    )

    return {
        "total_meals": len(meals),
        "meals": meals.to_dict(orient="records")
    }



# --------------------------------------------------
# 6. RECURSIVE FORECASTING
# --------------------------------------------------

@app.post("/forecast")
def forecast_demand(request: ForecastRequest):

    center_id = request.center_id
    meal_id = request.meal_id
    horizon = request.horizon

    # Find centre-meal metadata
    selected_metadata = metadata[
        (metadata["center_id"] == center_id) &
        (metadata["meal_id"] == meal_id)
    ]

    if selected_metadata.empty:
        raise HTTPException(
            status_code=404,
            detail="Centre ID or meal ID not found."
        )

    row = selected_metadata.iloc[0]

    # Create a local history lookup so predictions
    # do not modify the original historical data.
    local_history = dict(history_lookup)

    # Check whether the combination has historical demand
    if not any(
        key[0] == center_id and key[1] == meal_id
        for key in local_history
    ):
        raise HTTPException(
            status_code=404,
            detail="No historical demand found for this combination."
        )

    forecast_results = []

    start_week = LATEST_WEEK + 1

    for step in range(horizon):

        current_week = start_week + step

        # Retrieve the previous four calendar weeks
        previous_orders = []

        for lag in range(1, 5):

            key = (
                center_id,
                meal_id,
                current_week - lag
            )

            if key not in local_history:
                raise HTTPException(
                    status_code=422,
                    detail=(
                        f"Insufficient consecutive historical "
                        f"data for forecasting week {current_week}."
                    )
                )

            previous_orders.append(local_history[key])

        # Construct model features
        features = {
            "lag_1": previous_orders[0],
            "lag_2": previous_orders[1],
            "lag_3": previous_orders[2],
            "lag_4": previous_orders[3],

            "rolling_avg_3": np.mean(previous_orders[:3]),
            "rolling_avg_4": np.mean(previous_orders),

            "category": row["category"],
            "cuisine": row["cuisine"],
            "center_type": row["center_type"],
            "city_code": row["city_code"],
            "region_code": row["region_code"],
            "op_area": row["op_area"]
        }

        feature_columns = [
            "lag_1", "lag_2", "lag_3", "lag_4",
            "rolling_avg_3", "rolling_avg_4",
            "category", "cuisine", "center_type",
            "city_code", "region_code", "op_area"
        ]

        input_df = pd.DataFrame(
            [features],
            columns=feature_columns
        )

        # Predict demand
        prediction = float(model.predict(input_df)[0])
        prediction = max(0.0, prediction)

        # Store prediction for the next recursive step
        local_history[
            (center_id, meal_id, current_week)
        ] = prediction

        forecast_results.append({
            "week": current_week,
            "predicted_orders": round(prediction, 2)
        })

    return {
        "center_id": center_id,
        "meal_id": meal_id,
        "forecast_horizon": horizon,
        "forecasts": forecast_results
    }


# --------------------------------------------------
# 7. INVENTORY RECOMMENDATION
# --------------------------------------------------

@app.post("/inventory/recommendation")
def inventory_recommendation(request: InventoryRequest):

    required_stock = (
        request.predicted_demand + request.safety_stock
    )

    replenishment_quantity = max(
        0,
        required_stock - request.current_stock
    )

    return {
        "predicted_demand": request.predicted_demand,
        "current_stock": request.current_stock,
        "safety_stock": request.safety_stock,
        "recommended_replenishment": round(
            replenishment_quantity, 2
        )
    }
