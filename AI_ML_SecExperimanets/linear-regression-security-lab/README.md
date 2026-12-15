# Linear Regression Security Lab

A local educational lab showing how a machine-learning model can be reached through an HTTP API, how requests can be abused, and how basic defensive controls work.

## 1. Environment

Use a virtual environment on Fedora/Linux:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If you prefer your existing Conda environment, activate it and install `requirements.txt` there instead.

## 2. Configure the API key

Generate a random key:

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Set it in the current terminal. Replace the example value with the generated key:

```bash
export API_KEY='paste-your-generated-key-here'
export RATE_LIMIT=10
export RATE_WINDOW_SECONDS=60
```

Do not commit real keys to Git or place them in notebooks.

## 3. Start the API

From the project directory:

```bash
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Binding to `127.0.0.1` keeps this lab accessible only from the local machine. Do not expose it publicly for these exercises.

Open:
- Health check: http://127.0.0.1:8000/health
- Interactive API documentation: http://127.0.0.1:8000/docs

## 4. Make a legitimate prediction

In a second terminal, activate the same environment and set the same API key:

```bash
export API_KEY='paste-the-same-generated-key-here'
curl -i -X POST http://127.0.0.1:8000/predict \
  -H "Content-Type: application/json" \
  -H "X-API-Key: $API_KEY" \
  -d '{"hours": 6}'
```

Expected prediction: approximately 70 marks.

The accepted input range is 0 through 12 hours. This is a deliberately chosen teaching boundary, not a universal rule for real datasets.

## 5. Run attack simulations

With the API running:

```bash
python scripts/attack_simulations.py
```

The script tests:
1. A normal authenticated request.
2. A request without an API key.
3. Negative, very large, and out-of-range values.
4. Incorrect data types, null values, and unexpected fields.
5. Repeated requests that should trigger HTTP 429.

Expected defensive outcomes:
- Missing/incorrect key: HTTP 401.
- Invalid input: HTTP 422.
- Too many requests: HTTP 429.
- Valid request: HTTP 200.

## 6. Run the data-poisoning demonstration

This experiment is offline and does not modify the API model:

```bash
python scripts/poisoning_experiment.py
```

It compares a model trained on clean observations with one trained after adding a deliberately corrupted label. Compare the slope, intercept, and hold-out mean absolute error.

## 7. What each defence does

| Control | Purpose | Limitation |
|---|---|---|
| API-key authentication | Restricts access to callers with a key | Keys can be stolen; use a proper identity system for production |
| Pydantic validation | Rejects invalid types and values outside the chosen range | Valid-looking inputs can still be adversarial |
| Rate limiting | Restricts repeated requests per client IP | In-memory limiter is single-process and can be bypassed by distributed clients |
| Audit logging | Records authentication failures, rate-limit events and successful predictions | Logs need retention, access controls and monitoring |
| Hold-out evaluation | Helps detect model-quality degradation | Requires representative, trusted evaluation data |

## 8. Research questions and measurements

Record:
- Attack scenario and request payload.
- HTTP status and API response.
- Whether the request reached the prediction function.
- Model prediction for accepted requests.
- Relevant security log event.
- Whether the defensive control worked.

For the poisoning experiment, record:
- Clean and poisoned coefficients.
- Clean and poisoned intercepts.
- Hold-out MAE before and after poisoning.

## 9. Important limitations

This is a local teaching lab, not a production security gateway:
- The rate limiter stores state in process memory.
- API-key authentication is intentionally basic.
- There is no TLS because the service is bound to localhost.
- The model is trained in code on a tiny synthetic dataset.
- The poisoning example demonstrates training-data integrity risk, not a remote API attack.

For production, use HTTPS, managed secrets, stronger authentication/authorization, a shared rate limiter, network controls, monitoring, model/data provenance, and a protected training pipeline.
