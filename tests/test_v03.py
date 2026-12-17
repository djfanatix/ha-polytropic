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
        self.assertIn("custom:mushroom-entity-card", text)
        self.assertIn("card_mod", text)
        self.assertNotIn("gauge", text)
        self.assertIn("custom:polytropic-scene", text)
        self.assertNotIn("thermostat", text)
        history = next(s for s in self.config["views"][0]["sections"]
                       if s["cards"][0].get("heading") == "Historique local")
        self.assertEqual(history["visibility"][0]["state"], "on")
        self.assertEqual([c["card"]["graph_span"] for c in history["cards"][2:]],
                         ["24h", "7d", "14d"])

    def test_english(self):
        enhance(self.config, [self.ids], True)
        text = json.dumps(localize(self.config))
        self.assertIn("Local history", text)
        self.assertIn('"language": "en"', text)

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
            if premium:
                self.assertEqual(config["views"][0]["sections"][0]["cards"][0]["language"], "fr")
                self.assertIn("Historique local", text)
                continue
            for label in ("Piscine", "Dernières valeurs connues", "Hivernage", "Entrée eau",
                          "Dernière mesure", "Appels utilisés", "Expiration de la clé"):
                self.assertIn(label, text)
            for label in ("Pool", "Winter mode", "Last reading", "Last known values",
                          "Water inlet", "Calls used", "Key expiry", "Saved readings"):
                self.assertNotIn(label, text)


    def test_explicit_language_both_layouts(self):
        for premium in (False, True):
            for language, title in (("en", "Pool"), ("fr", "Piscine")):
                config = present(build_dashboard([self.ids]), [self.ids], premium, language)
                first = config["views"][0]["sections"][0]["cards"][0]
                if premium:
                    self.assertEqual(first["language"], language)
                else:
                    self.assertEqual(first["heading"], title)
                self.assertIn("binary_sensor.online", json.dumps(config))
