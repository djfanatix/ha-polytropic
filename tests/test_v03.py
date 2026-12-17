import json
import sys
import unittest
from datetime import datetime, timezone, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "custom_components/polytropic"))
from dashboard import build_dashboard
from premium import enhance, localize, present
from readings import expiry_warning


class Premium(unittest.TestCase):
    def setUp(self):
        self.ids = {k: k.lower() for k in (
            "binary_sensor.recent", "binary_sensor.online", "binary_sensor.winter",
            "binary_sensor.fault", "binary_sensor.expiryWarning", "binary_sensor.isFlowing",
            "sensor.waterInTemperature", "sensor.waterOutTemperature", "sensor.lastReading",
            "sensor.lastwaterInTemperature", "select.period")}
        self.config = build_dashboard([self.ids])

    def test_native(self):
        self.assertNotIn("custom:", json.dumps(self.config))
        self.assertIn("binary_sensor.expirywarning", json.dumps(self.config))

    def test_premium(self):
        enhance(self.config, [self.ids])
        text = json.dumps(self.config)
        self.assertIn("custom:mushroom-template-card", text)
        self.assertIn("card_mod", text)
        self.assertIn("gauge", text)
        self.assertNotIn("thermostat", text)
        history = next(s for s in self.config["views"][0]["sections"]
                       if s["cards"][0]["heading"] == "Historique local")
        self.assertEqual(history["visibility"][0]["state"], "on")
        self.assertEqual([c["card"]["graph_span"] for c in history["cards"][2:]],
                         ["24h", "7d", "14d"])

    def test_english(self):
        enhance(self.config, [self.ids], True)
        text = json.dumps(localize(self.config))
        self.assertIn("Last known values", text)
        self.assertIn("Winter mode", text)

    def test_expiry(self):
        now = datetime.now(timezone.utc)
        self.assertIsNone(expiry_warning(None))
        self.assertTrue(expiry_warning((now + timedelta(days=28)).isoformat()))
        self.assertFalse(expiry_warning((now + timedelta(days=32)).isoformat()))

    def test_no_selector(self):
        self.ids.pop("select.period")
        enhance(self.config, [self.ids])
        self.assertEqual(json.dumps(self.config).count("custom:apexcharts-card"), 1)


    def test_french_default_both_layouts(self):
        self.ids.update({"sensor.apiUsed": "sensor.usage", "sensor.keyExpiresAt": "sensor.expiry"})
        for premium in (False, True):
            config = present(build_dashboard([self.ids]), [self.ids], premium)
            text = json.dumps(config, ensure_ascii=False)
            for label in ("Piscine", "Dernières valeurs connues", "Hivernage", "Entrée eau",
                          "Dernière mesure", "Appels utilisés", "Expiration de la clé"):
                self.assertIn(label, text)
            for label in ("Pool", "Winter mode", "Last reading", "Last known values",
                          "Water inlet", "Calls used", "Key expiry", "Saved readings"):
                self.assertNotIn(label, text)
            if premium:
                self.assertIn("Dernier relevé", text)

    def test_explicit_language_both_layouts(self):
        for premium in (False, True):
            for language, title in (("en", "Pool"), ("fr", "Piscine")):
                config = present(build_dashboard([self.ids]), [self.ids], premium, language)
                self.assertEqual(config["views"][0]["sections"][0]["cards"][0]["heading"], title)
                self.assertIn("binary_sensor.online", json.dumps(config))


    def test_scene_requires_explicit_opt_in(self):
        for premium, enabled in [(False, True), (True, False), (True, "false"), (True, None)]:
            result = present(build_dashboard([self.ids]), [self.ids], premium, "fr", enabled)
            self.assertNotIn("custom:polytropic-scene", json.dumps(result))
        default = present(build_dashboard([self.ids]), [self.ids], premium=True)
        self.assertIn("gauge", json.dumps(default))
        self.assertNotIn("custom:polytropic-scene", json.dumps(default))

    def test_animated_scene_multilingual(self):
        for language in ("en", "fr"):
            ids = [self.ids, {**self.ids, "switch.isOn": "switch.pump"}]
            result = present(build_dashboard(ids), ids, True, language, True)
            self.assertEqual(len(result["views"]), 2)
            for view in result["views"]:
                first = view["sections"][0]["cards"][0]
                self.assertEqual(first["type"], "custom:polytropic-scene")
                self.assertEqual(first["language"], language)
                self.assertNotIn("switch.pump", first["entities"].values())
                self.assertNotIn("gauge", json.dumps(view))
            self.assertIn("switch.pump", json.dumps(result))
