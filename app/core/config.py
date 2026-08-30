import os

try:
    from pydantic import SecretStr
    from pydantic_settings import BaseSettings

    class Settings(BaseSettings):
        API_KEY: SecretStr = SecretStr(os.getenv("API_KEY", "sentinel-secret-key"))
        DATABASE_URL: SecretStr = SecretStr(os.getenv("DATABASE_URL", "postgresql://sentinel_user:sentinel_pass@localhost:5432/sentinel_db"))
        REDPANDA_BROKERS: str = os.getenv("REDPANDA_BROKERS", "localhost:9092")
        RISK_TOPIC: str = os.getenv("RISK_TOPIC", "risk-evaluations")
        MAX_TRANSACTION_AMOUNT: float = float(os.getenv("MAX_TRANSACTION_AMOUNT", 1_000_000.0))
        MAX_TRANSACTION_VELOCITY: int = int(os.getenv("MAX_TRANSACTION_VELOCITY", 50))
        ML_MODEL_PATH: str = os.getenv("ML_MODEL_PATH", "app/infrastructure/ml/models/isolation_forest.pkl")
        ML_EXPLAINER_PATH: str = os.getenv("ML_EXPLAINER_PATH", "app/infrastructure/ml/models/explainer.pkl")

        class Config:
            env_file = ".env"
            extra = "ignore"

    settings = Settings()
except Exception:
    class SecretStrFallback:
        def __init__(self, val: str):
            self._val = val
        def get_secret_value(self) -> str:
            return self._val
        def __repr__(self):
            return "**********"
        def __str__(self):
            return "**********"

    class SettingsFallback:
        API_KEY = SecretStrFallback(os.getenv("API_KEY", "sentinel-secret-key"))
        DATABASE_URL = SecretStrFallback(os.getenv("DATABASE_URL", "postgresql://sentinel_user:sentinel_pass@localhost:5432/sentinel_db"))
        REDPANDA_BROKERS = os.getenv("REDPANDA_BROKERS", "localhost:9092")
        RISK_TOPIC = os.getenv("RISK_TOPIC", "risk-evaluations")
        MAX_TRANSACTION_AMOUNT = float(os.getenv("MAX_TRANSACTION_AMOUNT", 1_000_000.0))
        MAX_TRANSACTION_VELOCITY = int(os.getenv("MAX_TRANSACTION_VELOCITY", 50))
        ML_MODEL_PATH = os.getenv("ML_MODEL_PATH", "app/infrastructure/ml/models/isolation_forest.pkl")
        ML_EXPLAINER_PATH = os.getenv("ML_EXPLAINER_PATH", "app/infrastructure/ml/models/explainer.pkl")

    settings = SettingsFallback()
