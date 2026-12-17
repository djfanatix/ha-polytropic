"""Optional Mushroom, ApexCharts and card-mod presentation."""
COLORS = ["#1686D9", "#00AB98", "#ED9A36", "#8962CA"]
STYLE = """ha-card {
  border-radius: 20px;
  border: 1px solid rgba(26,150,178,.18);
  background: linear-gradient(145deg,rgba(37,177,201,.09),transparent 85%),var(--card-background-color);
  box-shadow: 0 4px 16px rgba(12,74,96,.05);
}"""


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


def enhance(config, pumps, english=False):
    for view, ids in zip(config["views"], pumps):
        # Exclude control entities: the illustration only reads telemetry.
        sources = {key.split(".", 1)[1]: value for key, value in ids.items()
                   if key.startswith(("sensor.", "binary_sensor."))}
        scene = {"type": "custom:polytropic-scene", "language": "en" if english else "fr",
                 "entities": sources, "grid_options": {"columns": "full", "rows": "auto"}}
        sections = [{"type": "grid", "column_span": 2, "cards": [scene]}]
        for section in view["sections"]:
            cards = section["cards"]
            name = cards[0]["heading"]
            if name not in ("Pilotage", "Fonctionnement", "Températures sur 24 h"):
                continue
            sections.append(section)
            if name == "Fonctionnement":
                for card in cards[1:]:
                    if card["type"] == "tile":
                        card["type"] = "custom:mushroom-entity-card"
                        card["icon_color"] = card.pop("color", "teal")
            if name == "Températures sur 24 h":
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
                if card["type"] in ("tile", "thermostat", "entities", "markdown"):
                    card["card_mod"] = {"style": STYLE}
                if name == "Températures sur 24 h":
                    card["grid_options"] = {"columns": "full", "rows": "auto"}
        view["sections"] = sections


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


def present(config, pumps, premium=False, language="fr"):
    """Generated labels are static. Never infer the user's language from the server."""
    english = language == "en"
    if premium:
        enhance(config, pumps, english)
    return localize(config) if english else config
