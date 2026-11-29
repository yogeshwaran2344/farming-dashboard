"""
Integration and API endpoint tests for FarmSense MLOps FastAPI backend.
Covers health checks, MLOps metadata, prediction service, and inference logging.
"""

import os
import sys
sys.path.insert(0, os.path.abspath("."))

import pytest
from server.app import (
    app,
    get_health,
    get_ml_model_info,
    predict_irrigation_need,
    get_inference_logs,
    MLPredictPayload
)


def test_health_check_endpoint():
    """Verify backend health endpoint returns healthy status and database connectivity."""
    data = get_health()
    assert data["status"] == "healthy"
    assert "totalPacketsRecorded" in data


def test_mlops_model_info_endpoint():
    """Verify GET /api/ml/model-info delivers registered champion model metadata."""
    data = get_ml_model_info()
    assert "model_name" in data
    assert "model_version" in data
    assert "evaluation_metrics" in data
    assert "features" in data
    assert len(data["features"]) == 9
    assert data["evaluation_metrics"]["r2_score"] > 0.95


def test_mlops_predict_irrigation_valid_payload():
    """Verify predict_irrigation yields expected structured advisory."""
    payload = MLPredictPayload(
        fieldId="field-1",
        soilMoisture=28.5,
        temperature=32.0,
        humidity=45.0,
        solarRadiation=650.0,
        soilTemperature=27.0,
        hoursSinceLastWater=8.0,
        cropStageIdx=2,
        cropWaterDemandKc=1.15,
        soilTypeIdx=1
    )
    result = predict_irrigation_need(payload)
    
    assert result["status"] == "success"
    assert "predictions" in result
    assert "modelMetadata" in result
    
    preds = result["predictions"]
    assert "predictedSoilMoisture1Hr" in preds
    assert "irrigationRecommended" in preds
    assert "confidenceScore" in preds
    assert 0.0 <= preds["predictedSoilMoisture1Hr"] <= 100.0
    assert preds["confidenceScore"] >= 0.90
    assert preds["irrigationRecommended"] is True  # Because moisture 28.5% < 40% threshold

    meta = result["modelMetadata"]
    assert meta["modelVersion"] == "v1.0.0-champion"
    assert meta["inferenceLatencyMs"] >= 0.0


def test_mlops_inference_logging():
    """Verify that every prediction call writes a verifiable audit record to ml_inference_logs table."""
    test_moisture = 22.34
    payload = MLPredictPayload(
        fieldId="test-audit-field",
        soilMoisture=test_moisture,
        temperature=30.0,
        humidity=50.0,
        solarRadiation=500.0,
        soilTemperature=26.0,
        hoursSinceLastWater=10.0,
        cropStageIdx=2,
        cropWaterDemandKc=1.1,
        soilTypeIdx=1
    )
    predict_irrigation_need(payload)

    # Query logged predictions
    logs = get_inference_logs(limit=10)
    assert isinstance(logs, list)
    assert len(logs) > 0
    
    # Check that latest log matches our input
    latest = logs[0]
    assert latest["fieldId"] == "test-audit-field"
    assert latest["soilMoisture"] == test_moisture
    assert "predictedMoisture" in latest
    assert "latencyMs" in latest
    assert latest["modelVersion"] == "v1.0.0-champion"
    assert latest["status"] == "success"
