from fastapi import FastAPI, Depends, Header, HTTPException, Request
from sqlalchemy.orm import Session
from fastapi.responses import Response
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
import time
import logging

from .db import SessionLocal, engine, Base
from . import crud, schemas, models

# Enable middleware
from app.middleware.request_id import RequestIDMiddleware
from app.middleware.logging import AccessLogMiddleware


# -----------------------------
# Database setup
# -----------------------------
Base.metadata.create_all(bind=engine)

# -----------------------------
# Logging setup
# -----------------------------
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("user-metadata-service")

# -----------------------------
# FastAPI app
# -----------------------------
app = FastAPI(title="User Metadata Service - CODEVYASA Assignment")

# Enable middlewares
app.add_middleware(RequestIDMiddleware)
app.add_middleware(AccessLogMiddleware)

# -----------------------------
# Prometheus Metrics
# -----------------------------
TOTAL_REQUESTS = Counter(
    "total_requests",
    "Total HTTP requests",
    ["method", "path"]
)

SUCCESS_COUNT = Counter(
    "success_count",
    "Successful requests"
)

FAILURE_COUNT = Counter(
    "failure_count",
    "Failed requests"
)

REQUEST_LATENCY = Histogram(
    "request_latency_ms",
    "Request latency in milliseconds"
)

# -----------------------------
# DB Dependency
# -----------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# -----------------------------
# Metrics Middleware
# -----------------------------
@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    start_time = time.time()
    TOTAL_REQUESTS.labels(request.method, request.url.path).inc()

    try:
        response = await call_next(request)

        # Correct success/failure logic
        if 200 <= response.status_code < 300:
            SUCCESS_COUNT.inc()
        else:
            FAILURE_COUNT.inc()

        return response

    except Exception as e:
        FAILURE_COUNT.inc()
        logger.exception("Request failed: %s", e)
        raise

    finally:
        latency_ms = (time.time() - start_time) * 1000
        REQUEST_LATENCY.observe(latency_ms)

# -----------------------------
# Routes
# -----------------------------
@app.get("/")
def health_check():
    return {"status": "User Metadata Service running"}

@app.post("/user", response_model=schemas.UserOut)
def create_user(
    payload: schemas.UserCreate,
    db: Session = Depends(get_db),
    idempotency_key: str | None = Header(default=None)
):
    """
    Create user with idempotency support.
    If idempotency_key is provided, duplicate requests return same result.
    """
    try:
        user = crud.create_user(db, payload, idempotency_key)
        if not user:
            raise HTTPException(status_code=500, detail="User creation failed")
        return user

    except Exception as e:
        logger.exception("Error creating user")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/user/{user_id}", response_model=schemas.UserOut)
def get_user(user_id: str, db: Session = Depends(get_db)):
    user = crud.get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@app.get("/metrics")
def metrics():
    """
    Prometheus metrics endpoint
    """
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
