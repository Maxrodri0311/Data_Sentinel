import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
try:
    import shap
except ImportError:
    shap = None
import logging

import os
import joblib
from app.core.config import settings

logger = logging.getLogger(__name__)

class RiskModelSingleton:
    """
    Stateful Singleton: Previene la recarga del modelo en memoria por cada request.
    Optimiza el overhead del I/O de disco y permite el offload seguro al ProcessPoolExecutor.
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
        logger.info("Inicializando RiskModelSingleton: Cargando Isolation Forest...")
        
        if not os.path.exists(settings.ML_MODEL_PATH) or not os.path.exists(settings.ML_EXPLAINER_PATH):
            logger.warning("Faltan binarios de ML. Predicciones caerán al Fallback.")
            return

        try:
            self.model = joblib.load(settings.ML_MODEL_PATH)
            self.explainer = joblib.load(settings.ML_EXPLAINER_PATH)
            logger.info("Modelos cargados exitosamente en RAM.")
        except Exception as e:
            logger.error(f"Fallo en carga de modelos: {e}")

    def predict_risk(self, amount: float, hour_of_day: int, velocity_1h: int, cross_border: int) -> dict:
        if self.model is None or self.explainer is None:
            raise ValueError("Modelo no inicializado.")
            
        input_data = pd.DataFrame([{
            "amount": amount,
            "hour_of_day": hour_of_day,
            "velocity_1h": velocity_1h,
            "cross_border": cross_border
        }])
        
        # Inferencia bruta (Scikit-Learn es CPU-bound síncrono por defecto)
        decision_score = self.model.decision_function(input_data)[0]
        
        # Mapeo a dominio de negocio (Score 0-100 para motores de reglas downstream)
        risk_score = float(np.clip(50 - (decision_score * 500), 0.0, 100.0))
        
        # XAI (Explainable AI): SHAP garantiza interpretabilidad para auditoría regulatoria (GRC)
        shap_values = self.explainer.shap_values(input_data)
        
        # Abstracción de versionado (Compatibilidad con SHAP < 0.40 y >= 0.40)
        if isinstance(shap_values, list):
            shap_values = shap_values[0]
            
        contributions = dict(zip(self.feature_names, shap_values[0]))
        
        # Ordenamiento O(N log N) para extraer el feature causal dominante
        sorted_features = sorted(contributions.items(), key=lambda x: abs(x[1]), reverse=True)
        top_feature, top_contribution = sorted_features[0]
        
        # Umbral heurístico. TODO: Mover a settings (Feature Flag)
        is_anomaly = risk_score > 70.0
        
        if is_anomaly:
            narrative = f"ALTO RIESGO ({risk_score:.1f}/100). Anomalía detectada, causalidad principal: '{top_feature}'."
        else:
            narrative = f"Normal ({risk_score:.1f}/100). Comportamiento dentro del baseline."
            
        return {
            "risk_score": round(risk_score, 2),
            "is_anomaly": is_anomaly,
            "narrative": narrative,
            "shap_top_feature": top_feature
        }

risk_model = RiskModelSingleton()
