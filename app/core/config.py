from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # API Config
    API_KEY: str = "sentinel-secret-key"
    
    # Risk Config
    MAX_TRANSACTION_AMOUNT: float = 1_000_000.0
    MAX_TRANSACTION_VELOCITY: int = 50
    
    # ML Config
    ML_MODEL_PATH: str = "app/infrastructure/ml/models/isolation_forest.pkl"
    ML_EXPLAINER_PATH: str = "app/infrastructure/ml/models/explainer.pkl"

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()
