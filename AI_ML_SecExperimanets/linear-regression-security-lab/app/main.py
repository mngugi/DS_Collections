import logging
import os
import secrets
import threading
import time
from collections import defaultdict, deque
from typing import Annotated

import numpy as np
from fastapi import Depends, FastAPI, Header, HTTPException, Request, status
from pydantic import BaseModel, ConfigDict, Field
from sklearn.linear_model import LinearRegression

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger("linear-regression-security-lab")

API_KEY = os.getenv("API_KEY", "")
RATE_LIMIT = int(os.getenv("RATE_LIMIT", "10"))
RATE_WINDOW_SECONDS = int(os.getenv("RATE_WINDOW_SECONDS", "60"))

if not API_KEY:
    raise RuntimeError(
        "API_KEY is not set. Set it in your environment before starting the API."
    )
if RATE_LIMIT < 1 or RATE_WINDOW_SECONDS < 1:
    raise RuntimeError("RATE_LIMIT and RATE_WINDOW_SECONDS must be positive.")

# Deliberately simple teaching dataset: Marks = 10 * Hours + 10.
X_TRAIN = np.array([[1], [2], [3], [4], [5], [6], [7], [8]], dtype=float)
Y_TRAIN = np.array([20, 30, 40, 50, 60, 70, 80, 90], dtype=float)

model = LinearRegression()
model.fit(X_TRAIN, Y_TRAIN)

app = FastAPI(
    title="Linear Regression Security Lab",
    version="1.0.0",
    description="A deliberately small API for defensive machine-learning experiments.",
)

# In-memory limiter for a single-process local lab only.
_request_times: dict[str, deque[float]] = defaultdict(deque)
_rate_lock = threading.Lock()


class PredictionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    hours: Annotated[float, Field(ge=0, le=12, allow_inf_nan=False)]


class PredictionResponse(BaseModel):
    input_hours: float
    predicted_marks: float
    model: str


def require_api_key(
    x_api_key: Annotated[str | None, Header()] = None,
) -> None:
    if not x_api_key or not secrets.compare_digest(x_api_key, API_KEY):
        logger.warning("authentication_failed")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid API key",
        )


def enforce_rate_limit(request: Request) -> None:
    client_ip = request.client.host if request.client else "unknown"
    now = time.monotonic()
    cutoff = now - RATE_WINDOW_SECONDS

    with _rate_lock:
        timestamps = _request_times[client_ip]
        while timestamps and timestamps[0] <= cutoff:
            timestamps.popleft()

        if len(timestamps) >= RATE_LIMIT:
            logger.warning("rate_limit_exceeded client=%s", client_ip)
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Rate limit exceeded. Try again later.",
                headers={"Retry-After": str(RATE_WINDOW_SECONDS)},
            )

        timestamps.append(now)


@app.get("/health")
def health():
    # Intentionally public and returns no model internals or secrets.
    return {"status": "ok"}


@app.post(
    "/predict",
    response_model=PredictionResponse,
    dependencies=[Depends(require_api_key), Depends(enforce_rate_limit)],
)
def predict(payload: PredictionRequest):

    # Model-domain validation
    if not 1 <= payload.hours <= 8:
        logger.warning(
            "out_of_training_domain input_hours=%s",
            payload.hours
        )

        raise HTTPException(
            status_code=422,
            detail="Input outside the model training domain (1-8 hours)"
        )

    prediction = float(
        model.predict(np.array([[payload.hours]], dtype=float))[0]
    )

    logger.info(
        "prediction_completed input_hours=%s",
        payload.hours
    )

    return PredictionResponse(
        input_hours=payload.hours,
        predicted_marks=round(prediction, 2),
        model="LinearRegression"
    )
