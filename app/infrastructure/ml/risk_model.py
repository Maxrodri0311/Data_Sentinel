import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
import shap
import logging

import os
import joblib
from app.core.config import settings

logger = logging.getLogger(__name__)

class RiskModelSingleton:
    """
    Singleton pattern for loading the ML Model and SHAP Explainer once in memory.
    """
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(RiskModelSingleton, cls).__new__(cls)
            cls._instance.model = None
            cls._instance.explainer = None
            cls._instance.feature_names = ["amount", "hour_of_day", "velocity_1h", "cross_border"]
        return cls._instance

    def load_model(self):
        """
        Loads the pre-trained Isolation Forest model and SHAP explainer from disk.
        """
        logger.info("Initializing RiskModelSingleton: Loading Isolation Forest...")
        
        if not os.path.exists(settings.ML_MODEL_PATH) or not os.path.exists(settings.ML_EXPLAINER_PATH):
            logger.warning("ML Models not found on disk. Run scripts/train_model.py first. ML predictions will fail.")
            return

        try:
            self.model = joblib.load(settings.ML_MODEL_PATH)
            self.explainer = joblib.load(settings.ML_EXPLAINER_PATH)
            logger.info("ML Model and SHAP Explainer loaded successfully.")
        except Exception as e:
            logger.error(f"Failed to load ML models: {e}")

    def predict_risk(self, amount: float, hour_of_day: int, velocity_1h: int, cross_border: int) -> dict:
        """
        Returns a risk score (0-100) and a human-readable SHAP narrative.
        """
        if self.model is None or self.explainer is None:
            raise ValueError("Model is not initialized.")
            
        input_data = pd.DataFrame([{
            "amount": amount,
            "hour_of_day": hour_of_day,
            "velocity_1h": velocity_1h,
            "cross_border": cross_border
        }])
        
        # decision_function gives negative for anomalies, positive for normal.
        decision_score = self.model.decision_function(input_data)[0]
        
        # Transform decision score to a 0-100 risk score
        risk_score = float(np.clip(50 - (decision_score * 500), 0.0, 100.0))
        
        # Generate Narrative using SHAP
        shap_values = self.explainer.shap_values(input_data)
        
        # Handle SHAP output format depending on version
        if isinstance(shap_values, list):
            shap_values = shap_values[0]
            
        contributions = dict(zip(self.feature_names, shap_values[0]))
        
        # Sort features by absolute contribution to the anomaly
        sorted_features = sorted(contributions.items(), key=lambda x: abs(x[1]), reverse=True)
        top_feature, top_contribution = sorted_features[0]
        
        is_anomaly = risk_score > 70.0
        
        if is_anomaly:
            narrative = f"ALTO RIESGO ({risk_score:.1f}/100). La transacción es anómala, empujada principalmente por el factor '{top_feature}'."
        else:
            narrative = f"Normal ({risk_score:.1f}/100). No se detectaron anomalías significativas."
            
        return {
            "risk_score": round(risk_score, 2),
            "is_anomaly": is_anomaly,
            "narrative": narrative,
            "shap_top_feature": top_feature
        }

risk_model = RiskModelSingleton()
