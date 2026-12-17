from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "custom_components/polytropic"))
from readings import merge_readings, fresh, quota_fields
from dashboard import build_dashboard


class Readings(unittest.TestCase):
    def setUp(self):
        self.now = datetime.now(timezone.utc)
        self.state = {"readingDate": self.now.isoformat(), "online": True, "waterInTemperature": 24}

    def test_recent(self):
        self.assertTrue(fresh(self.state))
        for value in [None, "bad", (self.now - timedelta(hours=1)).isoformat()]:
            self.assertFalse(fresh(dict(self.state, readingDate=value)))

    def test_offline(self):
        _, saved = merge_readings({"a": self.state}, ["a"], {}, {})
        data, cache = merge_readings({"a": {"online": False}}, ["a"], saved, {})
        self.assertEqual(data["a"]["lastwaterInTemperature"], 24)
        self.assertFalse(data["a"]["recent"])
        self.assertNotIn("waterInTemperature", data["a"])
        self.assertEqual(cache, saved)

    def test_first_winter(self):
        data, _ = merge_readings({"a": {"online": False}}, ["a"], {}, {})
        self.assertIsNone(data["a"]["lastReading"])
        self.assertIsNone(data["a"]["lastwaterInTemperature"])

    def test_revoked_device(self):
        self.assertEqual(merge_readings({}, [], {"removed": self.state}, {}), ({}, {}))

    def test_quota(self):
        self.assertEqual(quota_fields({"calls": {"used": 501, "limit": 500}})["apiRemaining"], 0)


class Dashboard(unittest.TestCase):
    def setUp(self):
        self.ids = {"binary_sensor.online": "binary_sensor.link",
                    "binary_sensor.recent": "binary_sensor.recent",
                    "sensor.waterInTemperature": "sensor.renamed",
                    "sensor.lastwaterInTemperature": "sensor.saved"}

    def test_read_only(self):
        config = json.dumps(build_dashboard([self.ids]))
        self.assertIn("sensor.renamed", config)
        self.assertNotIn("Pilotage", config)
        self.assertNotIn("custom:", config)

    def test_multi(self):
        pump = dict(self.ids)
        pump["climate.thermostat"] = "climate.pool"
        views = build_dashboard([self.ids, pump])["views"]
        self.assertNotIn("climate.pool", json.dumps(views[0]))
        controls = next(s for s in views[1]["sections"] if s["cards"][0]["heading"] == "Pilotage")
        self.assertEqual(controls["visibility"][0]["state"], "on")
        self.assertEqual(controls["cards"][1]["entity"], "climate.pool")
