
import joblib
import numpy as np
import pandas as pd

from pathlib import Path


# Path to the saved XGBoost pipeline
MODEL_PATH = (
    Path(__file__).resolve().parent.parent
    / "models"
    / "xgboost_car_price_pipeline.joblib"
)

# Load the model only once
_model = None


def load_model():
    global _model

    if _model is None:
        if not MODEL_PATH.exists():
            raise FileNotFoundError(
                f"Model file not found: {MODEL_PATH}"
            )

        _model = joblib.load(MODEL_PATH)

    return _model


def predict_car_price(car_data):

    # Keep exactly the same feature names and order
    feature_columns = [
        "brand",
        "model",
        "model_year",
        "milage",
        "fuel_type",
        "ext_col",
        "int_col",
        "accident",
        "clean_title",
        "horsepower",
        "engine_size",
        "cylinders",
        "transmission_type"
    ]

    # Convert form data into the correct types
    input_data = {
        "brand": car_data["brand"],
        "model": car_data["model"],
        "model_year": int(car_data["model_year"]),
        "milage": float(car_data["milage"]),
        "fuel_type": car_data["fuel_type"],
        "ext_col": car_data["ext_col"],
        "int_col": car_data["int_col"],
        "accident": int(car_data["accident"]),
        "clean_title": car_data["clean_title"],
        "horsepower": (
            float(car_data["horsepower"])
            if car_data["horsepower"] is not None
            else np.nan
        ),
        "engine_size": (
            float(car_data["engine_size"])
            if car_data["engine_size"] is not None
            else np.nan
        ),
        "cylinders": (
            float(car_data["cylinders"])
            if car_data["cylinders"] is not None
            else np.nan
        ),
        "transmission_type": car_data["transmission_type"]
    }

    # Create DataFrame
    input_df = pd.DataFrame(
        [input_data],
        columns=feature_columns
    )

    # Load model and predict
    model = load_model()

    predicted_log_price = model.predict(input_df)[0]

    # Reverse log1p transformation
    predicted_price = np.expm1(predicted_log_price)

    return round(float(predicted_price), 2)
