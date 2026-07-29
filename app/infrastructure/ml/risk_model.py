import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
import shap
import logging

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

    def train_mock_model(self):
        """
        Trains an Isolation Forest model using synthetic data for the MVP.
        In a production scenario, this would load a pre-trained .pkl file from S3/GCS.
        """
        logger.info("Initializing RiskModelSingleton: Training mock Isolation Forest...")
        
        # Generate synthetic normal transactions
        np.random.seed(42)
        normal_data = pd.DataFrame({
            "amount": np.random.normal(loc=150.0, scale=50.0, size=1000),
            "hour_of_day": np.random.randint(8, 20, size=1000),
            "velocity_1h": np.random.poisson(lam=2, size=1000),
            "cross_border": np.random.choice([0, 1], size=1000, p=[0.95, 0.05])
        })
        
        # Generate synthetic anomalous transactions (fraud patterns)
        fraud_data = pd.DataFrame({
            "amount": np.random.uniform(5000.0, 20000.0, size=50),
            "hour_of_day": np.random.choice([2, 3, 4], size=50),
            "velocity_1h": np.random.poisson(lam=15, size=50),
            "cross_border": np.ones(50)
        })
        
        # Train model
        train_df = pd.concat([normal_data, fraud_data], ignore_index=True)
        
        self.model = IsolationForest(contamination=0.05, random_state=42)
        self.model.fit(train_df)
        
        # Initialize SHAP Explainer
        # Isolation Forest is a tree-based model, so TreeExplainer works well
        self.explainer = shap.TreeExplainer(self.model)
        
        logger.info("Mock model trained and SHAP Explainer initialized successfully.")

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
