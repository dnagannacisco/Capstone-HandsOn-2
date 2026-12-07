from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.exceptions import DeviceAlreadyExistsError, DeviceNotFoundError
from app.repositories.in_memory import InMemoryDeviceRepository
from app.schemas import (
    AlertResponse, DeviceCreate, DeviceResponse, DeviceSummary, ProbeResponse, StatusUpdate,
)
from app.services.device_service import DeviceService
from app.services.probe import simulate_device_probe

app = FastAPI(title="NetPulse")

# Shared instance so every request sees the same in-memory data.
repository = InMemoryDeviceRepository()
service = DeviceService(repository)


@app.exception_handler(DeviceNotFoundError)
async def device_not_found_handler(request: Request, exc: DeviceNotFoundError) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(DeviceAlreadyExistsError)
async def device_exists_handler(request: Request, exc: DeviceAlreadyExistsError) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": str(exc)})


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/devices", status_code=status.HTTP_201_CREATED, response_model=DeviceResponse)
def create_device(device: DeviceCreate) -> DeviceResponse:
    return service.create_device(device)


@app.get("/devices", response_model=list[DeviceResponse])
def list_devices() -> list[DeviceResponse]:
    return service.list_devices()


# Static route must be declared before /devices/{device_id}.
@app.get("/devices/summary", response_model=DeviceSummary)
def device_summary() -> DeviceSummary:
    return service.get_device_summary()


@app.get("/devices/{device_id}", response_model=DeviceResponse)
def get_device(device_id: str) -> DeviceResponse:
    return service.get_device(device_id)


@app.patch("/devices/{device_id}/status", response_model=DeviceResponse)
def update_device_status(device_id: str, update: StatusUpdate) -> DeviceResponse:
    return service.update_status(device_id, update.status)


@app.get("/devices/{device_id}/probe", response_model=ProbeResponse)
async def probe_device(device_id: str) -> ProbeResponse:
    service.get_device(device_id)
    return ProbeResponse(**await simulate_device_probe(device_id))


@app.get("/alerts", response_model=list[AlertResponse])
def list_alerts() -> list[AlertResponse]:
    return service.list_alerts()
