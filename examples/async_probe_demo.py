import asyncio
from time import perf_counter

from app.services.probe import simulate_device_probe

DEVICE_IDS = ["RTR-101", "SW-102", "AP-103"]


async def run_sequential() -> list[dict]:
    return [await simulate_device_probe(device_id) for device_id in DEVICE_IDS]


async def run_concurrent() -> list[dict]:
    return list(await asyncio.gather(*(simulate_device_probe(d) for d in DEVICE_IDS)))


async def main() -> None:
    for label, runner in (("Sequential", run_sequential), ("Concurrent", run_concurrent)):
        start = perf_counter()
        results = await runner()
        elapsed = perf_counter() - start
        print(f"{label} results: {results}")
        print(f"{label} elapsed: {elapsed:.2f}s\n")


if __name__ == "__main__":
    asyncio.run(main())
