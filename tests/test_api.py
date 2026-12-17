import sys
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "custom_components/polytropic"))
from api import Client, ApiError, Unauthorized, validate


def response(status, data):
    obj = MagicMock(status=status, headers={"Retry-After": "60"})
    obj.__aenter__.return_value = obj
    obj.json = AsyncMock(return_value=data)
    return obj


class Tests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.session = MagicMock()
        self.client = Client(self.session, "dummy")

    async def test_group(self):
        self.session.request.return_value = response(200, {"devices": [{"id": "a"}, {"id": "b"}]})
        self.assertEqual(list(await self.client.states()), ["a", "b"])
        self.session.request.assert_called_once()

    async def test_auth(self):
        self.session.request.return_value = response(401, {})
        with self.assertRaises(Unauthorized):
            await self.client.devices()

    async def test_limit(self):
        self.session.request.return_value = response(429, {})
        for _ in range(2):
            with self.assertRaises(ApiError):
                await self.client.states()
        self.session.request.assert_called_once()

    async def test_pending(self):
        self.session.request.side_effect = [
            response(202, {"status": "pending", "operationId": "abc"}),
            response(200, {"status": "succeeded"})]
        with patch("api.asyncio.sleep", new_callable=AsyncMock):
            await self.client.write("a", {"isOn": True})
        self.assertEqual([c.args[0] for c in self.session.request.call_args_list], ["PATCH", "GET"])

    def test_temperature(self):
        cap = dict(parameter="targetTemperature", type="number", min=8, max=32, step=1)
        state = dict(online=True, readingDate="2026-01-01T00:00:00Z")
        validate(cap, state, 28)
        for value in [7, 33, 25.5]:
            with self.assertRaises(ApiError):
                validate(cap, state, value)

    def test_auto(self):
        with self.assertRaises(ApiError):
            validate(dict(parameter="powerMode", type="enum", values=["eco"]),
                     dict(mode="auto", online=True, readingDate="today"), "eco")
