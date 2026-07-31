import uuid
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from contextvars import ContextVar

from contextlib import asynccontextmanager
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

# Import the main API router
from app.api.v1.api import api_router
from app.infrastructure.ml.risk_model import risk_model
from app.infrastructure.logging.logger import correlation_id_ctx_var

# Setup Rate Limiter
limiter = Limiter(key_func=get_remote_address, default_limits=["10/minute"])

from fastapi.responses import JSONResponse

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Load ML Model as Singleton on startup from disk
    risk_model.load_model()
    yield
    # Cleanup on shutdown
    pass

app = FastAPI(
    title="Data Sentinel",
    description="Enterprise Data Quality & Security Pipeline",
    version="1.0.0",
    lifespan=lifespan
)

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """
    Manejador global de excepciones (RFC 7807 Problem Details).
    Previene el volcado de Stack Traces (Fuga de información).
    """
    return JSONResponse(
        status_code=500,
        content={
            "type": "about:blank",
            "title": "Internal Server Error",
            "status": 500,
            "detail": "Ha ocurrido un error inesperado. Consulte el Trace ID.",
            "instance": request.url.path,
            "trace_id": correlation_id_ctx_var.get()
        }
    )

from fastapi.exceptions import RequestValidationError

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    Validación estricta de fronteras (RFC 7807). 
    Rechazo seguro de payloads malformados/ataques.
    """
    errors = [{"loc": " -> ".join([str(x) for x in err["loc"]]), "msg": err["msg"]} for err in exc.errors()]
    return JSONResponse(
        status_code=422,
        content={
            "type": "about:blank",
            "title": "Unprocessable Entity",
            "status": 422,
            "detail": "El payload no cumple con el esquema estricto (Zero-Trust).",
            "instance": request.url.path,
            "trace_id": correlation_id_ctx_var.get(),
            "validation_errors": errors
        }
    )

# Apply Rate Limiter
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# CORS configuration
origins = [
    "http://localhost",
    "http://localhost:8000",
    "http://localhost:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Correlation ID Middleware for Observability
@app.middleware("http")
async def add_correlation_id(request: Request, call_next):
    correlation_id = request.headers.get("X-Correlation-ID", str(uuid.uuid4()))
    # Set the correlation ID in context and request state
    correlation_id_ctx_var.set(correlation_id)
    request.state.correlation_id = correlation_id
    
    response = await call_next(request)
    response.headers["X-Correlation-ID"] = correlation_id
    return response

# Include the API v1 router
app.include_router(api_router, prefix="/api/v1")

@app.get("/")
def root():
    return {"message": "Welcome to Data Sentinel API. Visit /docs for documentation."}
