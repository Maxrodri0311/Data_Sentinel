from pydantic import SecretStr
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Vault MCP Simulated Secrets (Zero-Trust)
    # Credenciales nunca deben estar hardcodeadas. Se inyectan vía ENV o Vault Provider.
    API_KEY: SecretStr
    DATABASE_URL: SecretStr
    
    # Event-Driven Config (Redpanda MCP)
    REDPANDA_BROKERS: str = "localhost:9092"
    RISK_TOPIC: str = "risk-evaluations"
    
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
