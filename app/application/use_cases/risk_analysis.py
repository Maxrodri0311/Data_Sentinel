import asyncio
import logging
from concurrent.futures import ProcessPoolExecutor
from app.infrastructure.ml.risk_model import risk_model
from app.core.config import settings

logger = logging.getLogger(__name__)

# Executor pool dimensionado según la CPU para cargas ML pesadas, previniendo
# el bloqueo del Event Loop en operaciones CPU-bound (IsolationForest).
_ml_executor = ProcessPoolExecutor(max_workers=2)

async def evaluate_transaction_risk(transaction_data: dict) -> dict:
    """
    Motor de Riesgo Híbrido Asíncrono:
    Delega el cálculo matemático a un pool de procesos para garantizar
    la alta disponibilidad y concurrencia del Event Loop.
    """
    amount = transaction_data.get("amount", 0)
    hour_of_day = transaction_data.get("hour_of_day", 12)
    velocity_1h = transaction_data.get("velocity_1h", 0)
    cross_border = transaction_data.get("cross_border", 0)
    
    # 1. REGLAS DURAS (O(1) - Ejecución directa en el Event Loop)
    if amount > settings.MAX_TRANSACTION_AMOUNT:
        return {
            "risk_score": 100.0,
            "is_anomaly": True,
            "narrative": f"ALTO RIESGO (100.0/100). Regla DURA activada: Monto excede límite máximo permitido ({settings.MAX_TRANSACTION_AMOUNT}).",
            "shap_top_feature": None
        }
    if velocity_1h > settings.MAX_TRANSACTION_VELOCITY:
        return {
            "risk_score": 90.0,
            "is_anomaly": True,
            "narrative": f"ALTO RIESGO (90.0/100). Regla DURA activada: Alta frecuencia de transacciones (>{settings.MAX_TRANSACTION_VELOCITY}).",
            "shap_top_feature": None
        }
        
    # 2. MODELO ML (CPU-bound - Offload al ProcessPoolExecutor)
    try:
        loop = asyncio.get_running_loop()
        ml_result = await loop.run_in_executor(
            _ml_executor,
            risk_model.predict_risk,
            amount, hour_of_day, velocity_1h, cross_border
        )
        return ml_result
    except Exception as e:
        logger.error(f"Fallo crítico en sub-proceso de ML: {e}")
        # Degradación controlada (Fallback)
        return {
            "risk_score": 0.0,
            "is_anomaly": False,
            "narrative": f"Fallback: Error evaluando modelo ML. {str(e)}",
            "shap_top_feature": None
        }
