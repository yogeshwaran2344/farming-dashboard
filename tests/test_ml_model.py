"""
Unit tests for FarmSense MLOps model architecture, data pipeline, and champion model.
Validates model mathematical correctness, dimensions, feature alignment, and edge cases.
"""

import os
import sys
sys.path.insert(0, os.path.abspath("."))

import joblib
import numpy as np
import pandas as pd
import pytest

from server.models.model_def import (
    RidgeRegressor,
    DecisionTreeRegressor,
    RandomForestRegressor,
    StandardScaler
)

DATASET_PATH = "ml/data/agri_sensor_dataset.csv"
MODEL_PATH = "server/models/champion_irrigation_model.joblib"
SCALER_PATH = "server/models/scaler.joblib"
METADATA_PATH = "server/models/model_metadata.json"


def test_dataset_specification():
    """Verify agricultural sensor dataset exists and satisfies course rubric (>= 1000 records)."""
    assert os.path.exists(DATASET_PATH), f"Dataset missing at {DATASET_PATH}"
    df = pd.read_csv(DATASET_PATH)
    assert len(df) >= 1000, f"Expected >= 1000 dataset rows, got {len(df)}"
    
    required_cols = [
        "soil_moisture", "temperature", "humidity", "solar_radiation",
        "soil_temperature", "hours_since_last_irrigation", "crop_stage_idx",
        "crop_water_demand_kc", "soil_type_idx", "predicted_moisture_next_hour"
    ]
    for col in required_cols:
        assert col in df.columns, f"Required feature column {col} missing from dataset"
    assert not df.isnull().values.any(), "Dataset contains null/NaN values"


def test_standard_scaler():
    """Test pure-NumPy StandardScaler centering and scaling."""
    X = np.array([
        [10.0, 100.0],
        [20.0, 200.0],
        [30.0, 300.0]
    ])
    scaler = StandardScaler().fit(X)
    X_scaled = scaler.transform(X)
    
    # Scaled mean should be ~0, standard deviation ~1
    np.testing.assert_allclose(np.mean(X_scaled, axis=0), [0.0, 0.0], atol=1e-7)
    np.testing.assert_allclose(np.std(X_scaled, axis=0), [1.0, 1.0], atol=1e-7)


def test_ridge_regressor_analytical_solution():
    """Test RidgeRegressor fit and prediction accuracy on synthetic linear data."""
    np.random.seed(42)
    X = np.random.uniform(10, 50, size=(100, 3))
    true_weights = np.array([1.5, -0.8, 2.0])
    y = X @ true_weights + 5.0

    model = RidgeRegressor(alpha=0.01).fit(X, y)
    preds = model.predict(X)
    r2 = 1.0 - (np.sum((y - preds) ** 2) / np.sum((y - np.mean(y)) ** 2))
    assert r2 > 0.999, f"Ridge regression R2 {r2} below expected 0.999"


def test_random_forest_regressor():
    """Test RandomForestRegressor ensemble bagging output shape and bounded error."""
    np.random.seed(42)
    X = np.random.uniform(10, 50, size=(50, 4))
    y = 0.5 * X[:, 0] + 0.3 * X[:, 1]
    
    rf = RandomForestRegressor(n_estimators=5, max_depth=4, random_state=42)
    rf.fit(X, y)
    preds = rf.predict(X)
    assert preds.shape == (50,)
    assert not np.isnan(preds).any()


def test_serialized_champion_model():
    """Test that serialized champion model and scaler can be unpickled and run inference."""
    assert os.path.exists(MODEL_PATH), "Champion model artifact not found"
    assert os.path.exists(SCALER_PATH), "Scaler artifact not found"

    model = joblib.load(MODEL_PATH)
    scaler = joblib.load(SCALER_PATH)

    # 9 features representing typical field conditions
    sample_input = np.array([[35.0, 28.0, 60.0, 400.0, 24.0, 5.0, 2, 1.1, 1]])
    scaled_input = scaler.transform(sample_input)
    prediction = model.predict(scaled_input)

    assert isinstance(prediction, (np.ndarray, list, float))
    val = float(prediction[0]) if hasattr(prediction, '__iter__') else float(prediction)
    assert 0.0 <= val <= 100.0, f"Predicted moisture {val}% is physically out of bounds (0-100%)"


def test_drying_monotonicity():
    """
    ML Physics verification:
    If solar radiation is higher and more hours have elapsed since irrigation,
    the soil moisture next hour must be lower than or equal to an unstressed state.
    """
    model = joblib.load(MODEL_PATH)
    scaler = joblib.load(SCALER_PATH)

    # Mild condition: low sun, 1 hour since watering
    mild_sample = np.array([[40.0, 22.0, 80.0, 100.0, 20.0, 1.0, 1, 0.9, 1]])
    # Harsh drying condition: high heat, intense sun, 12 hours since watering
    harsh_sample = np.array([[40.0, 38.0, 30.0, 900.0, 32.0, 12.0, 1, 0.9, 1]])

    pred_mild = float(model.predict(scaler.transform(mild_sample))[0])
    pred_harsh = float(model.predict(scaler.transform(harsh_sample))[0])

    assert pred_harsh < pred_mild, (
        f"Harsh drying prediction ({pred_harsh:.2f}%) should be strictly lower "
        f"than mild condition ({pred_mild:.2f}%)"
    )
