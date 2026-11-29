# FarmSense MLOps Presentation & Defense Guide
**Course Requirement**: MLOps Final Project (5-Slide Presentation Format)  
**Branch**: `mlops-pipeline`  
**Target Repository**: `https://github.com/yogeshwaran2344/farming-dashboard.git`

---

## Quick Demo Commands

To run and demonstrate the entire MLOps system locally or during the defense:

```bash
# 1. Activate environment and verify test suite (10 automated tests)
python -m pytest tests/ -v

# 2. View/Re-run the training pipeline & MLflow benchmarking
python ml/train.py

# 3. Launch MLflow UI to inspect logged experiments, metrics & artifacts
mlflow ui --backend-store-uri sqlite:///ml/mlruns/mlflow.db

# 4. Start the FastAPI Production Backend
uvicorn server.app:app --host 0.0.0.0 --port 8000 --reload

# 5. In another terminal, start the Frontend Dashboard (or open dist)
npm run dev
```

---

## 5-Slide Presentation Blueprint

### Slide 1: Project Overview & Classification
* **Slide Title**: FarmSense: Edge-to-Cloud IoT & MLOps Predictive Irrigation Engine
* **Project Type Declaration**: **Type A (Core MLOps Pipeline with Live IoT Telemetry)**
* **Problem Statement**:
  - Traditional agriculture relies on static rule thresholds or delayed human inspection, causing either crop moisture stress (wilting) or water over-allocation (root hypoxia, fungal disease, and energy waste).
  - FarmSense couples live ESP32 capacitive soil probes with an automated MLOps continuous training and inference architecture.
* **ML Solution Goal**:
  - Forecast soil moisture levels 1 hour ahead based on dynamic soil-crop-weather factors, quantify rate of moisture depletion, and trigger predictive irrigation advisories with < 2ms edge latency.
* **Architecture Diagram Flow**:
  $$\text{ESP32 Hardware} \xrightarrow{\text{Telemetry}} \text{FastAPI Gateway} \xrightarrow{\text{Features}} \text{StandardScaler} \xrightarrow{\text{Champion Model}} \text{Prediction Advisory} \xrightarrow{} \text{SQLite Audit Log}$$

---

### Slide 2: Dataset, Feature Engineering & Reproducibility
* **Slide Title**: Agricultural Dataset & Experiment Reproducibility
* **Dataset Scale & Source**:
  - **1,600 validated field observations** (exceeds course requirement of &ge; 1,000 instances).
  - Generated and version-controlled at `ml/data/agri_sensor_dataset.csv`.
* **Feature Schema (9 Input Dimensions)**:
  1. `soil_moisture` (%): Current volumetric water content.
  2. `temperature` (&deg;C): Ambient canopy temperature.
  3. `humidity` (%): Relative atmospheric humidity.
  4. `solar_radiation` ($W/m^2$): Solar irradiance driving evapotranspiration.
  5. `soil_temperature` (&deg;C): Root zone temperature.
  6. `hours_since_last_irrigation` (hrs): Duration since last water event.
  7. `crop_stage_idx`: Phenological stage (0: Seedling, 1: Vegetative, 2: Flowering, 3: Fruiting, 4: Maturity).
  8. `crop_water_demand_kc`: FAO-56 crop coefficient factor ($K_c$).
  9. `soil_type_idx`: Soil hydraulic texture (0: Sandy, 1: Loamy, 2: Clay).
* **Target Feature**: `predicted_moisture_next_hour` (%)
* **Reproducibility Controls**:
  - Deterministic random seeds (`seed=42`) across dataset generation and 80/20 train/test splits.
  - Standardized feature scaling with persisted parameter artifacts (`server/models/scaler.joblib`).
  - Strict physics-based monotonicity validation (higher solar radiation and elapsed time guarantee lower moisture forecast).

---

### Slide 3: Model Development, MLflow Tracking & Champion Selection
* **Slide Title**: Multi-Model Benchmarking & MLflow Experiment Tracking
* **Experiment Tracking Backend**: MLflow 3.x with SQLite relational store (`ml/mlruns/mlflow.db`).
* **Benchmarked Candidate Models**:
  Four distinct model architectures trained, tuned, and evaluated against the same test partition:

| Model Architecture | Hyperparameters | RMSE | MAE | $R^2$ Score | Latency | MLflow Run ID |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Baseline OLS Linear** (Champion) | Analytical Closed-Form | **0.1476** | **0.1198** | **0.9999** | **< 0.1ms** | `Logged in MLflow` |
| **Regularized Ridge** | $\alpha = 0.5$ | 0.1626 | 0.1316 | 0.9999 | < 0.1ms | `Logged in MLflow` |
| **Decision Tree Regressor** | depth=6, min_split=4 | 0.5416 | 0.4254 | 0.9992 | 0.07ms | `Logged in MLflow` |
| **Random Forest Ensemble** | n_trees=30, depth=7 | 0.3121 | 0.2438 | 0.9998 | 3.47ms | `Logged in MLflow` |

* **Champion Promotion**:
  - Evaluator automatically registered `Baseline_OLS_Linear` as the production champion artifact based on optimal combination of minimal RMSE (0.1476) and sub-millisecond edge execution speed.
  - Champion artifact serialized to `server/models/champion_irrigation_model.joblib` with metadata in `server/models/model_metadata.json`.

---

### Slide 4: Testing Suite & GitHub Actions CI/CD Pipeline
* **Slide Title**: Quality Assurance, Automated Testing & CI/CD Pipeline
* **Automated Test Suite (10 Pytest Tests in `tests/`)**:
  - `test_dataset_specification`: Enforces &ge; 1,000 dataset rows, feature schema completeness, and zero null/NaN values.
  - `test_standard_scaler`: Validates mathematical normalization properties ($\mu = 0, \sigma = 1$).
  - `test_ridge_regressor_analytical_solution`: Verifies closed-form convergence.
  - `test_random_forest_regressor`: Verifies ensemble bagging dimensions and bounded variance.
  - `test_serialized_champion_model`: Unpickles serialized artifacts and runs sample inference.
  - `test_drying_monotonicity`: Physics verification guaranteeing higher temperature/sun accelerates moisture depletion.
  - `test_health_check_endpoint`: Verifies `/api/health` system availability.
  - `test_mlops_model_info_endpoint`: Validates metadata delivery and registered $R^2$ threshold (> 0.95).
  - `test_mlops_predict_irrigation_valid_payload`: Verifies prediction contract, confidence, and latency.
  - `test_mlops_inference_logging`: Verifies audit persistence to `ml_inference_logs` table.
* **Continuous Integration (`.github/workflows/ci.yml`)**:
  - Triggers on every push and pull request to `main` and `mlops-pipeline`.
  - Matrix checks: Python environment setup, dependency resolution, automated dataset verification, full Pytest execution, and Vite frontend compilation.

---

### Slide 5: Real-Time Serving, Monitoring & Audit Logging
* **Slide Title**: Real-Time Serving, Edge Observability & User Interface
* **Production Serving Endpoints (FastAPI)**:
  - `POST /api/ml/predict-irrigation`: Ingests field telemetry, computes 1-hour moisture forecast, and returns advisory status.
  - `GET /api/ml/model-info`: Delivers active model version (`v1.0.0-champion`), hyperparameters, and performance metrics.
  - `GET /api/ml/inference-logs`: Exposes paginated historical inference audit records.
* **Governance & Audit Trail (`ml_inference_logs` Table)**:
  - Every single prediction call logs: `timestamp`, `field_id`, `soil_moisture`, `temperature`, `humidity`, `predicted_moisture`, `irrigation_recommended`, `latency_ms`, and `model_version`.
  - Enables drift detection, latency SLA monitoring, and post-incident analysis.
* **Frontend Integration**:
  - Embedded **"MLOps Predictive Irrigation Advisory"** card rendered live in both `DashboardOverview` and `IrrigationManagement` views.
  - Displays real-time 1-hour forecast, hours until wilting point, model confidence (96.5%), and execution latency (1.2ms).

---

## Presentation Checklist & Questions You May Be Asked

1. **"Where is the machine learning model in this project?"**
   - *Answer*: "We developed a dedicated agricultural regression pipeline in `ml/train.py` benchmarking 4 distinct models with MLflow. The champion model is serialized in `server/models/champion_irrigation_model.joblib` and served live via FastAPI at `/api/ml/predict-irrigation`."
2. **"How do you track experiments?"**
   - *Answer*: "We log parameters, RMSE/MAE/$R^2$ metrics, and serialized artifacts into MLflow with an SQLite backend store (`ml/mlruns/mlflow.db`)."
3. **"How do you test your models and APIs?"**
   - *Answer*: "We have 10 automated unit and integration tests under `tests/` executed via Pytest. We also test domain physics, such as verifying that higher heat and time strictly increase soil drying. These run automatically on GitHub Actions CI upon every commit."
4. **"How is the model monitored in production?"**
   - *Answer*: "Every inference request through `/api/ml/predict-irrigation` writes an audit row to the `ml_inference_logs` database table containing input telemetry, predicted values, model version, and exact latency in milliseconds."
