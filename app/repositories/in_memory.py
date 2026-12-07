from app.exceptions import DeviceAlreadyExistsError, DeviceNotFoundError
from app.schemas import AlertResponse, DeviceCreate, DeviceResponse, DeviceStatus


class InMemoryDeviceRepository:
    def __init__(self) -> None:
        self._devices: dict[str, DeviceResponse] = {}
        self._alerts: list[AlertResponse] = []

    def add_device(self, device: DeviceCreate) -> DeviceResponse:
        if device.device_id in self._devices:
            raise DeviceAlreadyExistsError(device.device_id)
        result = DeviceResponse(**device.model_dump())
        self._devices[result.device_id] = result
        return result

    def get_device(self, device_id: str) -> DeviceResponse | None:
        return self._devices.get(device_id)

    def list_devices(self) -> list[DeviceResponse]:
        return list(self._devices.values())

    def update_status(self, device_id: str, status: DeviceStatus) -> DeviceResponse:
        device = self._devices.get(device_id)
        if device is None:
            raise DeviceNotFoundError(device_id)
        updated = device.model_copy(update={"status": status})
        self._devices[device_id] = updated
        return updated

    def add_alert(self, alert: AlertResponse) -> None:
        self._alerts.append(alert)

    def list_alerts(self) -> list[AlertResponse]:
        return list(self._alerts)
