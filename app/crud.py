from sqlalchemy.orm import Session
from .models import User, IdempotencyRecord
from app.resilience.circuit_breaker import CircuitBreaker
from tenacity import retry, wait_random_exponential, stop_after_attempt
import json
import hashlib
import logging

logger = logging.getLogger("app")

# -----------------------------
# Circuit Breaker
# -----------------------------
breaker = CircuitBreaker(failure_threshold=3, recovery_timeout_s=30)

# -----------------------------
# Helpers
# -----------------------------
def hash_request(data):
    return hashlib.sha256(
        json.dumps(data, sort_keys=True).encode()
    ).hexdigest()


def user_to_dict(user: User):
    return {
        "user_id": user.user_id,
        "name": user.name,
        "email": user.email,
        "phone": user.phone,
        "created_at": str(user.created_at),
    }


# -----------------------------
# Retry with Exponential Backoff + Jitter
# -----------------------------
@retry(
    wait=wait_random_exponential(multiplier=1, max=5),
    stop=stop_after_attempt(3),
)
def create_user(db: Session, payload, idem_key: str):

    def db_logic():

        # -----------------------------
        # Idempotency check
        # -----------------------------
        if idem_key:
            record = db.get(IdempotencyRecord, idem_key)
            if record:
                logger.info("Idempotent replay detected")
                return json.loads(record.response_json)

        # -----------------------------
        # Duplicate email check
        # -----------------------------
        existing = db.query(User).filter(
            User.email == payload.email
        ).first()

        if existing:
            return user_to_dict(existing)

        # -----------------------------
        # Create new user
        # -----------------------------
        user = User(**payload.dict())
        db.add(user)
        db.commit()
        db.refresh(user)

        # -----------------------------
        # Save idempotency record
        # -----------------------------
        if idem_key:
            record = IdempotencyRecord(
                key=idem_key,
                request_hash=hash_request(payload.dict()),
                response_json=json.dumps(user_to_dict(user)),
            )
            db.add(record)
            db.commit()

        return user_to_dict(user)

    # -----------------------------
    # Circuit breaker wrapping DB logic
    # -----------------------------
    return breaker.call(db_logic)


# -----------------------------
# GET user
# -----------------------------
def get_user(db: Session, user_id: str):
    user = db.get(User, user_id)
    if not user:
        return None
    return user_to_dict(user)
