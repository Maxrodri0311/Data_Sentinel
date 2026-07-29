import logging
from pythonjsonlogger import jsonlogger
from contextvars import ContextVar
import uuid

# Global ContextVar for tracing
correlation_id_ctx_var: ContextVar[str] = ContextVar("correlation_id", default=str(uuid.uuid4()))

class CorrelationIdFilter(logging.Filter):
    def filter(self, record):
        record.correlation_id = correlation_id_ctx_var.get()
        return True

def setup_logger():
    logger = logging.getLogger() # Configure root logger
    logger.setLevel(logging.INFO)
    
    # Clear existing handlers
    if logger.hasHandlers():
        logger.handlers.clear()

    logHandler = logging.StreamHandler()
    
    # Custom JSON format
    formatter = jsonlogger.JsonFormatter(
        '%(asctime)s %(levelname)s %(name)s %(correlation_id)s %(message)s'
    )
    logHandler.setFormatter(formatter)
    
    logger.addHandler(logHandler)
    logger.addFilter(CorrelationIdFilter())
    
    return logger

setup_logger()
logger = logging.getLogger("data_sentinel")
