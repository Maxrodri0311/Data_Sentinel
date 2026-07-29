import os
import sys
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
import shap
import joblib
import logging

# Ensure we can import app modules if run from root
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def train_and_save():
    logger.info("Starting model training script...")
    
    # Create directories if they don't exist
    os.makedirs(os.path.dirname(settings.ML_MODEL_PATH), exist_ok=True)
    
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
    
    train_df = pd.concat([normal_data, fraud_data], ignore_index=True)
    
    # Train Isolation Forest
    logger.info("Training Isolation Forest...")
    model = IsolationForest(contamination=0.05, random_state=42)
    model.fit(train_df)
    
    # Initialize SHAP TreeExplainer
    logger.info("Initializing SHAP Explainer...")
    explainer = shap.TreeExplainer(model)
    
    # Save artifacts
    logger.info(f"Saving model to {settings.ML_MODEL_PATH}")
    joblib.dump(model, settings.ML_MODEL_PATH)
    
    logger.info(f"Saving explainer to {settings.ML_EXPLAINER_PATH}")
    joblib.dump(explainer, settings.ML_EXPLAINER_PATH)
    
    logger.info("Training completed successfully.")

if __name__ == "__main__":
    train_and_save()
