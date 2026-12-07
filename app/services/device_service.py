from datetime import datetime, timezone

from app.exceptions import DeviceAlreadyExistsError, DeviceNotFoundError
from app.repositories.contracts import DeviceRepository
from app.schemas import (
    AlertResponse, DeviceCreate, DeviceResponse, DeviceStatus, DeviceSummary,
)


class DeviceService:
    def __init__(self, repository: DeviceRepository):
        self._repository = repository

    def create_device(self, device: DeviceCreate) -> DeviceResponse:
        if self._repository.get_device(device.device_id) is not None:
            raise DeviceAlreadyExistsError(device.device_id)
        return self._repository.add_device(device)

    def get_device(self, device_id: str) -> DeviceResponse:
        device = self._repository.get_device(device_id)
        if device is None:
            raise DeviceNotFoundError(device_id)
        return device

    def list_devices(self) -> list[DeviceResponse]:
        return self._repository.list_devices()

    def update_status(self, device_id: str, status: DeviceStatus) -> DeviceResponse:
        device = self.get_device(device_id)
        updated = self._repository.update_status(device_id, status)
        if device.status == "online" and status == "offline":
            self._repository.add_alert(AlertResponse(
                device_id=device_id,
                message=f"Device {device_id} went offline",
                timestamp=datetime.now(timezone.utc),
            ))
        return updated

    def list_alerts(self) -> list[AlertResponse]:
        return self._repository.list_alerts()

    def get_device_summary(self) -> DeviceSummary:
        devices = self._repository.list_devices()
        status_counts: dict[str, int] = {"online": 0, "offline": 0}
        device_types: set[str] = set()
        for device in devices:
            status_counts[device.status] += 1
            device_types.add(device.device_type)
        return DeviceSummary(
            total_devices=len(devices),
            online_count=status_counts["online"],
            offline_count=status_counts["offline"],
            device_types=sorted(device_types),
        )
