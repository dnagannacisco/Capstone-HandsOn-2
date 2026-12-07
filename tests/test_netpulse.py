import asyncio

import pytest

from app.exceptions import DeviceAlreadyExistsError, DeviceNotFoundError
from app.repositories.in_memory import InMemoryDeviceRepository
from app.schemas import DeviceCreate
from app.services.device_service import DeviceService
from app.services.probe import simulate_device_probe


def make_device(device_id: str, device_type: str = "router", status: str = "online") -> DeviceCreate:
    return DeviceCreate(
        device_id=device_id, name=device_id, device_type=device_type,
        ip_address="192.168.10.1", status=status,
    )


@pytest.fixture
def service() -> DeviceService:
    return DeviceService(InMemoryDeviceRepository())


def test_empty_summary(service):
    summary = service.get_device_summary()
    assert summary.model_dump() == {
        "total_devices": 0, "online_count": 0, "offline_count": 0, "device_types": [],
    }


def test_populated_summary_with_sorted_unique_types(service):
    service.create_device(make_device("SW-1", "switch"))
    service.create_device(make_device("RTR-1", "router"))
    service.create_device(make_device("RTR-2", "router"))
    service.update_status("RTR-2", "offline")
    summary = service.get_device_summary()
    assert summary.total_devices == 3
    assert summary.online_count == 2
    assert summary.offline_count == 1
    assert summary.device_types == ["router", "switch"]


def test_duplicate_device_raises(service):
    service.create_device(make_device("RTR-1"))
    with pytest.raises(DeviceAlreadyExistsError):
        service.create_device(make_device("RTR-1"))


def test_missing_device_raises(service):
    with pytest.raises(DeviceNotFoundError):
        service.get_device("missing")
    with pytest.raises(DeviceNotFoundError):
        service.update_status("missing", "offline")


def test_single_alert_for_repeated_offline(service):
    service.create_device(make_device("RTR-1"))
    service.update_status("RTR-1", "offline")
    service.update_status("RTR-1", "offline")
    assert len(service.list_alerts()) == 1


def test_simulated_probe():
    result = asyncio.run(simulate_device_probe("RTR-1"))
    assert result == {"device_id": "RTR-1", "reachable": True, "simulated": True}
