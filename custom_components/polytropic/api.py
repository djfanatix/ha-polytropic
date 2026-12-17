"""Polyconnect v1. Never replay a write."""
import asyncio
from time import monotonic
from urllib.parse import quote


class ApiError(Exception):
    pass


class Unauthorized(ApiError):
    pass


class Client:
    def __init__(self, session, key):
        self.session = session
        self._key = key
        self.pause = {}
        self.lock = asyncio.Lock()

    async def call(self, path, body=None):
        bucket = path if body else ("operations" if path.startswith("operations/") else "read")
        if monotonic() < self.pause.get(bucket, 0):
            raise ApiError("Retry later")
        async with self.session.request(
            "PATCH" if body else "GET",
            "https://public.api.mytech-connect.io/v1/" + path,
            headers={"Authorization": "Bearer " + self._key},
            json=body, timeout=15, allow_redirects=False,
        ) as response:
            if response.status == 401:
                raise Unauthorized()
            if response.status == 429:
                delay = max(1, int(response.headers.get("Retry-After", "60")))
                self.pause[bucket] = monotonic() + delay
                raise ApiError(f"Quota exceeded. Retry in {delay}s")
            if response.status not in (200, 202):
                raise ApiError(f"Polyconnect HTTP {response.status}")
            result = await response.json()
            if not isinstance(result, dict):
                raise ApiError("Invalid response")
            return result

    async def devices(self):
        return {d["id"]: d for d in (await self.call("devices"))["devices"]
                if d.get("type") == "pool_heat_pump"}

    async def states(self):
        return {d["id"]: d for d in (await self.call("devices/state"))["devices"]}

    async def write(self, uid, field, value):
        async with self.lock:
            result = await self.call(f"devices/{quote(uid, safe='')}/parameters", {field: value})
            if result["status"] == "pending":
                path = "operations/" + quote(result["operationId"], safe="")
                for _ in range(16):
                    await asyncio.sleep(4)
                    result = await self.call(path)
                    if result["status"] != "pending":
                        break
            if result["status"] != "succeeded":
                raise ApiError("Command not confirmed. Check device state.")


def validate(cap, state, value):
    key = cap["parameter"]
    if state.get("online") is not True or not state.get("readingDate"):
        raise ApiError("No live device")
    if cap["type"] == "number":
        if not cap["min"] <= value <= cap["max"] or value % cap["step"]:
            raise ApiError("Invalid temperature")
    elif cap["type"] == "enum":
        if value not in cap["values"]:
            raise ApiError("Invalid option")
    elif cap["type"] != "boolean" or type(value) is not bool:
        raise ApiError("Invalid setting")
    if key == "powerMode" and state.get("mode") == "auto" and value != "smart":
        raise ApiError("Auto requires smart")
    low, high = "solarLowThreshold", "solarHighThreshold"
    pair = {**state, key: value}
    if key in (low, high) and None not in (pair.get(low), pair.get(high)) and pair[low] > pair[high]:
        raise ApiError("Invalid solar thresholds")
