"""Optional Mushroom, ApexCharts and card-mod presentation."""
COLORS = ["#1686D9", "#00AB98", "#ED9A36", "#8962CA"]
STYLE = """ha-card {
  border-radius: 20px;
  border: 1px solid rgba(26,150,178,.18);
  background: linear-gradient(145deg,rgba(37,177,201,.09),transparent 85%),var(--card-background-color);
  box-shadow: 0 4px 16px rgba(12,74,96,.05);
}"""
HERO = """ha-card {
  border-radius: 22px; border: 0; padding: 12px;
  background: radial-gradient(ellipse at 97% 0%,#087e88,transparent 70%),#073d56;
  --primary-text-color: white; --secondary-text-color: #cefbff;
  --card-primary-color: white; --card-secondary-color: #cefbff;
  color: white;
}"""


def banner(ids, english):
    def test(field):
        return "is_state('" + ids.get("binary_sensor." + field, "binary_sensor.pac_missing") + "', 'on')"

    winter, recent, online = map(test, ["winter", "recent", "online"])
    labels = (["Winter mode", "Live", "Waiting for data", "Offline or unavailable"]
              if english else ["Hivernage", "En direct", "En attente", "Hors ligne ou indisponible"])
    title = ("{% if " + winter + " %}" + labels[0] + "{% elif " + recent + " %}" + labels[1]
             + "{% elif " + online + " %}" + labels[2] + "{% else %}" + labels[3] + "{% endif %}")
    stamp = ids.get("sensor.lastReading", "sensor.pac_missing")
    date = ("{% set t = as_timestamp(states('" + stamp + "'), none) %}"
            "{% if t is not none %}{{ t | timestamp_custom('%d/%m/%Y · %H:%M', true) }}"
            "{% else %}—{% endif %}")
    return {"type": "custom:mushroom-template-card", "primary": "POLYCONNECT   /   " + title,
            "secondary": ("Last reading · " if english else "Dernier relevé · ") + date,
            "icon": "mdi:pool", "color": "#62e7ed", "multiline_secondary": True,
            "tap_action": {"action": "none"}, "card_mod": {"style": HERO},
            "grid_options": {"columns": 12, "rows": "auto"}}


def graph(lines, span):
    series = []
    for index, line in enumerate(lines):
        item = dict(line, color=COLORS[index], stroke_width=2, extend_to=False,
                    curve="stepline" if index == 3 else "straight",
                    show={"in_header": False})
        if span != "24h":
            item["group_by"] = {"duration": "1h" if span == "7d" else "2h",
                                "func": "last" if index == 3 else "avg", "fill": "null"}
        series.append(item)
    return {"type": "custom:apexcharts-card", "graph_span": span, "series": series,
            "apex_config": {"chart": {"height": 268, "toolbar": {"show": False}},
                            "legend": {"position": "bottom"}, "tooltip": {"shared": True},
                            "grid": {"strokeDashArray": 4}},
            "card_mod": {"style": STYLE}}


def enhance(config, pumps, english=False, animated_scene=False):
    for view, ids in zip(config["views"], pumps):
        if animated_scene:
            sources = {key.split(".", 1)[1]: value for key, value in ids.items()
                       if key.startswith(("sensor.", "binary_sensor."))}
            scene = {"type": "custom:polytropic-scene", "language": "en" if english else "fr",
                     "entities": sources, "grid_options": {"columns": "full", "rows": "auto"}}
            retained = [section for section in view["sections"]
                        if section["cards"][0]["heading"] in
                        ("Pilotage", "Fonctionnement", "Températures sur 24 h")]
            view["sections"] = [{"type": "grid", "column_span": 2, "cards": [scene]}, *retained]
        for section in view["sections"]:
            cards = section["cards"]
            name = cards[0].get("heading")
            if not name:
                continue
            if name == "Piscine":
                cards.insert(1, banner(ids, english))
            if name in ("Températures", "Dernières valeurs connues"):
                for index, card in enumerate(cards):
                    if card["type"] != "tile":
                        continue
                    entity = card["entity"]
                    # A gauge needs a number. Keep a simple tile for missing readings.
                    minimum = -20 if card["name"] == "Air extérieur" else 0
                    gauge = {"type": "gauge", "entity": entity, "name": card["name"],
                             "needle": True, "min": minimum, "max": 45,
                             "segments": [{"from": minimum, "color": "#259BD5"},
                                          {"from": 18, "color": "#10B5B0"},
                                          {"from": 28, "color": "#EDAA46"}],
                             "card_mod": {"style": STYLE}}
                    valid = {"condition": "state", "entity": entity,
                             "state_not": ["unavailable", "unknown"]}
                    invalid = {"condition": "state", "entity": entity,
                               "state": ["unavailable", "unknown"]}
                    cards[index] = {"type": "vertical-stack", "grid_options": {"columns": 6, "rows": "auto"},
                                    "cards": [{"type": "conditional", "conditions": [valid], "card": gauge},
                                              {"type": "conditional", "conditions": [invalid], "card": card}]}
            if name == "Températures" and all(k in ids for k in (
                    "sensor.waterInTemperature", "sensor.waterOutTemperature", "binary_sensor.isFlowing")):
                inlet = ids["sensor.waterInTemperature"]
                outlet = ids["sensor.waterOutTemperature"]
                flow = ids["binary_sensor.isFlowing"]
                delta = ("{% set a = states('" + inlet + "')|float(none) %}"
                         "{% set b = states('" + outlet + "')|float(none) %}"
                         "{% if a is not none and b is not none %}"
                         "{{ a }} °C   →   {{ b }} °C      ·      ΔT {{ (b-a)|round(1) }} °C"
                         "{% else %}—{% endif %}")
                cards.append({"type": "conditional", "conditions": [
                    {"condition": "state", "entity": flow, "state": "on"}],
                    "card": {"type": "custom:mushroom-template-card",
                             "primary": "Inlet → Outlet" if english else "Entrée → Sortie",
                             "secondary": delta, "icon": "mdi:water-pump", "color": "teal",
                             "card_mod": {"style": STYLE}}})
            if animated_scene and name == "Fonctionnement":
                for card in cards[1:]:
                    if card["type"] == "tile":
                        card["type"] = "custom:mushroom-entity-card"
                        card["icon_color"] = card.pop("color", "teal")
            if name == "Températures sur 24 h":
                if animated_scene:
                    section["column_span"] = 2
                lines = cards.pop()["entities"]
                cards[0]["heading"] = "Historique local"
                period = ids.get("select.period")
                if period:
                    cards.append({"type": "entities", "entities": [{"entity": period, "name": "Période"}]})
                    for option in ("24 h", "7 d", "14 d"):
                        cards.append({"type": "conditional", "conditions": [
                            {"condition": "state", "entity": period, "state": option}],
                            "card": graph(lines, option.replace(" ", ""))})
                else:
                    cards.append(graph(lines, "24h"))
            for card in cards:
                if animated_scene and name == "Températures sur 24 h":
                    card["grid_options"] = {"columns": "full", "rows": "auto"}
                if card["type"] in ("tile", "thermostat", "entities", "markdown"):
                    card["card_mod"] = {"style": STYLE}
                if card["type"] == "conditional" and card["card"]["type"] == "markdown":
                    if "Alarme" in card["card"]["content"] or "renouveler" in card["card"]["content"]:
                        card["card"]["card_mod"] = {"style": STYLE + " ha-card {border-left:4px solid #ed8736;}"}


EN = {
    "Piscine": "Pool", "Connexion": "Connection", "Dernière mesure": "Last reading",
    "Dernières valeurs connues": "Last known values", "Entrée eau": "Water inlet",
    "Sortie eau": "Water outlet", "Air extérieur": "Outdoor air", "Consigne": "Setpoint",
    "Températures": "Temperatures", "Pilotage": "Controls", "Eau de la piscine": "Pool water",
    "Marche / arrêt": "Power", "Régulation": "Power mode", "Seuil solaire bas": "Solar minimum",
    "Seuil solaire haut": "Solar maximum", "Fonctionnement": "Operating status",
    "En marche": "Power", "Débit": "Flow", "Dégivrage": "Defrost", "Alarmes": "Alarms",
    "Températures sur 24 h": "Temperatures · 24 h", "Historique local": "Local history",
    "Période": "Period", "Appels utilisés": "Calls used", "Restants": "Remaining",
    "Plafond quotidien": "Daily limit", "Expiration de la clé": "Key expiry",
    "**Hivernage** · Lecture horaire, commandes suspendues.": "**Winter mode** · Hourly readings, controls locked.",
    "**Alarme active** · Consulter Polyconnect.": "**Active alarm** · Check Polyconnect.",
    "**Clé à renouveler sous 30 jours** · Ouvrir Polyconnect.": "**Key expires within 30 days** · Open Polyconnect.",
    "**Installation hors ligne** · Vérifiez l’alimentation et la connexion si la PAC n’est pas en hivernage.":
        "**Offline** · Check power and connectivity unless the pump is winterized.",
    "**En attente de mesures récentes** · Le pilotage est suspendu.": "**Waiting for recent readings** · Controls locked.",
    "Valeurs mémorisées, hors temps réel. Une valeur inconnue indique l’absence de mesure enregistrée.":
        "Saved readings only. Unknown means no measurement has been recorded.",
}


def localize(value):
    if isinstance(value, dict):
        return {k: localize(v) for k, v in value.items()}
    if isinstance(value, list):
        return [localize(v) for v in value]
    return EN.get(value, value)


def present(config, pumps, premium=False, language="fr", animated_scene=False):
    """Generated labels are static. Never infer the user's language from the server."""
    english = language == "en"
    if premium:
        enhance(config, pumps, english, animated_scene=animated_scene is True)
    return localize(config) if english else config
