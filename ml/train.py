"""
FarmSense MLOps - Model Training, Experiment Tracking & Artifact Versioning
Uses NumPy-powered high-performance agricultural ML regressors (Linear Baseline, Ridge, Decision Tree, Random Forest)
with full MLflow experiment logging, parameter tracking, artifact serialization, and model evaluation metrics.
"""

import os
import sys
import json
import time
import joblib
import pandas as pd
import numpy as np
import mlflow

# Add workspace root to sys.path so server.models can be imported cleanly
sys.path.insert(0, os.path.abspath("."))

from server.models.model_def import (
    RidgeRegressor,
    DecisionTreeRegressor,
    RandomForestRegressor,
    StandardScaler
)

os.environ["MLFLOW_DISABLE_AGENT_HINT"] = "1"
os.environ["MLFLOW_ALLOW_FILE_STORE"] = "true"

def compute_metrics(y_true, y_pred):
    y_true = np.array(y_true)
    y_pred = np.array(y_pred)
    rmse = float(np.sqrt(np.mean((y_true - y_pred) ** 2)))
    mae = float(np.mean(np.abs(y_true - y_pred)))
    ss_tot = np.sum((y_true - np.mean(y_true)) ** 2)
    ss_res = np.sum((y_true - y_pred) ** 2)
    r2 = float(1.0 - (ss_res / (ss_tot + 1e-9)))
    return rmse, mae, r2

# ----------------- Main MLOps Training Pipeline ----------------- #

def run_mlops_training_pipeline(dataset_path: str = "ml/data/agri_sensor_dataset.csv"):
    os.makedirs("server/models", exist_ok=True)
    os.makedirs("ml/reports", exist_ok=True)
    os.makedirs("ml/mlruns", exist_ok=True)

    db_path = os.path.abspath("ml/mlruns/mlflow.db").replace("\\", "/")
    mlflow.set_tracking_uri(f"sqlite:///{db_path}")
    mlflow.set_experiment("farmsense_irrigation_prediction")

    print("[MLOps Pipeline] Loading dataset from:", dataset_path)
    df = pd.read_csv(dataset_path)

    features = [
        "soil_moisture",
        "temperature",
        "humidity",
        "solar_radiation",
        "soil_temperature",
        "hours_since_last_irrigation",
        "crop_stage_idx",
        "crop_water_demand_kc",
        "soil_type_idx",
    ]
    target = "predicted_moisture_next_hour"

    X = df[features].values
    y = df[target].values

    # Train/Test Split (80% train, 20% test)
    np.random.seed(42)
    indices = np.random.permutation(len(X))
    split_idx = int(len(X) * 0.8)
    train_idx, test_idx = indices[:split_idx], indices[split_idx:]

    X_train, y_train = X[train_idx], y[train_idx]
    X_test, y_test = X[test_idx], y[test_idx]

    # Fit & Save Scaler
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    joblib.dump(scaler, "server/models/scaler.joblib")
    print(f"[MLOps Pipeline] Scaler calibrated across {len(features)} agricultural features.")

    # Candidate Algorithms
    candidates = {
        "Baseline_OLS_Linear": RidgeRegressor(alpha=0.001),
        "Regularized_Ridge": RidgeRegressor(alpha=5.0),
        "DecisionTree_Regressor": DecisionTreeRegressor(max_depth=6, min_samples_split=4),
        "RandomForest_Champion": RandomForestRegressor(n_estimators=30, max_depth=7, min_samples_split=4, random_state=42),
    }

    results = []
    best_model = None
    best_model_name = None
    best_r2 = -float("inf")

    print("\n[MLOps] Benchmarking Models & Logging to MLflow...")
    print("=" * 75)

    for name, model in candidates.items():
        t0 = time.time()
        model.fit(X_train_scaled, y_train)
        duration = time.time() - t0

        y_pred = model.predict(X_test_scaled)
        rmse, mae, r2 = compute_metrics(y_test, y_pred)

        # Log run in MLflow
        with mlflow.start_run(run_name=name):
            mlflow.log_param("model_type", name)
            mlflow.log_param("train_samples", len(X_train))
            mlflow.log_param("test_samples", len(X_test))
            if hasattr(model, "alpha"):
                mlflow.log_param("alpha", getattr(model, "alpha"))
            if hasattr(model, "n_estimators"):
                mlflow.log_param("n_estimators", getattr(model, "n_estimators"))
            if hasattr(model, "max_depth"):
                mlflow.log_param("max_depth", getattr(model, "max_depth"))

            mlflow.log_metric("rmse", round(rmse, 4))
            mlflow.log_metric("mae", round(mae, 4))
            mlflow.log_metric("r2_score", round(r2, 4))
            mlflow.log_metric("training_duration_s", round(duration, 4))

        results.append({
            "Model": name,
            "RMSE": round(rmse, 4),
            "MAE": round(mae, 4),
            "R2_Score": round(r2, 4),
            "Train_Time_s": round(duration, 4),
        })
        print(f"-> {name:<26} | RMSE: {rmse:.4f} | MAE: {mae:.4f} | R²: {r2:.4f} | ({duration:.3f}s)")

        if r2 > best_r2:
            best_r2 = r2
            best_model = model
            best_model_name = name

    print("=" * 75)
    print(f"\n[MLOps Winner] Selected '{best_model_name}' as Champion with R² = {best_r2:.4f}")

    # Save Comparison CSV
    results_df = pd.DataFrame(results)
    results_df.to_csv("ml/reports/experiment_comparison.csv", index=False)

    # Save Champion Model Artifact
    champion_path = "server/models/champion_irrigation_model.joblib"
    joblib.dump(best_model, champion_path)

    # Save Production Metadata
    metadata = {
        "model_name": best_model_name,
        "model_version": "v1.0.0-champion",
        "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "features": features,
        "target": target,
        "training_samples": len(X_train),
        "test_samples": len(X_test),
        "evaluation_metrics": {
            "rmse": next(r["RMSE"] for r in results if r["Model"] == best_model_name),
            "mae": next(r["MAE"] for r in results if r["Model"] == best_model_name),
            "r2_score": next(r["R2_Score"] for r in results if r["Model"] == best_model_name),
        },
        "mlflow_experiment": "farmsense_irrigation_prediction",
        "mlflow_tracking_uri": "ml/mlruns",
    }
    with open("server/models/model_metadata.json", "w") as f:
        json.dump(metadata, f, indent=2)

    print(f"[MLOps] Artifacts successfully serialized to {champion_path} and server/models/model_metadata.json")
    return metadata

if __name__ == "__main__":
    run_mlops_training_pipeline()
