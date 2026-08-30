import pytest
import asyncio
from unittest.mock import patch
from app.application.use_cases.risk_analysis import evaluate_transaction_risk
from app.core.config import settings

def test_risk_hard_rule_amount():
    data = {
        "amount": settings.MAX_TRANSACTION_AMOUNT + 100,
        "hour_of_day": 12,
        "velocity_1h": 1,
        "cross_border": 0
    }
    result = asyncio.run(evaluate_transaction_risk(data))
    
    assert result["risk_score"] == 100.0
    assert result["is_anomaly"] is True
    assert "Regla DURA" in result["narrative"]

def test_risk_hard_rule_velocity():
    data = {
        "amount": 500,
        "hour_of_day": 12,
        "velocity_1h": settings.MAX_TRANSACTION_VELOCITY + 10,
        "cross_border": 0
    }
    result = asyncio.run(evaluate_transaction_risk(data))
    
    assert result["risk_score"] == 90.0
    assert result["is_anomaly"] is True
    assert "Regla DURA" in result["narrative"]

def test_risk_ml_fallback():
    with patch("app.infrastructure.ml.risk_model.risk_model.predict_risk", side_effect=Exception("Model not loaded")):
        data = {
            "amount": 500,
            "hour_of_day": 12,
            "velocity_1h": 2,
            "cross_border": 0
        }
        result = asyncio.run(evaluate_transaction_risk(data))
        
        assert result["risk_score"] == 0.0
        assert result["is_anomaly"] is False
        assert "Fallback" in result["narrative"]
