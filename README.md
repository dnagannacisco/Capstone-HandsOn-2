# NetPulse - Hands-on 2: Python Backend Fundamentals

FastAPI device monitoring API with an in-memory repository, a `DeviceRepository` Protocol,
a collection-based summary, centralized domain-error handlers and a simulated async probe.

## Run

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m uvicorn app.main:app --reload
```

Swagger UI: http://127.0.0.1:8000/docs

## Endpoints

`POST /devices`, `GET /devices`, `GET /devices/summary`, `GET /devices/{device_id}`,
`PATCH /devices/{device_id}/status`, `GET /devices/{device_id}/probe`, `GET /alerts`, `GET /health`

Errors: 409 duplicate device, 404 unknown device, 422 invalid input.
An alert is created only when a device changes from online to offline.

## Async demo and tests

```bash
.venv/bin/python -m examples.async_probe_demo
.venv/bin/python -m pytest -q
```

## Note: in-memory data resets

Data is stored in memory only. Restarting the server clears all devices and alerts.
Persistence is introduced in Hands-on 3.
