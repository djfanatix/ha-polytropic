"""Build native Lovelace cards from registry IDs. No dashboard writes."""


def build_dashboard(pumps):
    views = []
    for number, ids in enumerate(pumps, 1):
        title = "PAC" if len(pumps) == 1 else f"PAC {number}"
        sections = []

        def section(name, icon, cards, when=None):
            cards = [card for card in cards if card]
            if not cards:
                return
            block = {"type": "grid", "cards": [
                {"type": "heading", "heading": name, "icon": "mdi:" + icon}, *cards]}
            if when:
                block["visibility"] = when
            sections.append(block)

        def tile(key, name, icon, color="teal"):
            if key in ids:
                return dict(type="tile", entity=ids[key], name=name,
                            icon="mdi:" + icon, color=color)

        def condition(key, state, negate=False):
            return {"condition": "state", "entity": ids[key],
                    "state_not" if negate else "state": state}

        def note(text):
            return {"type": "markdown", "content": text}

        def rows(items):
            values = [{"entity": ids[k], "name": n} for k, n in items if k in ids]
            if values:
                return {"type": "entities", "show_header_toggle": False, "entities": values}

        ready = "binary_sensor.recent"
        online = "binary_sensor.online"
        live = [condition(ready, "on")] if ready in ids else None
        status = [tile(online, "Connexion", "access-point", "green"),
                  tile("sensor.lastReading", "Dernière mesure", "clock-outline", "blue")]
        winter = "binary_sensor.winter"
        normal = [condition(winter, "off")] if winter in ids else []
        for key, message in [(winter, "**Hivernage** · Lecture horaire, commandes suspendues."),
                             ("binary_sensor.fault", "**Alarme active** · Consulter Polyconnect."),
                             ("binary_sensor.expiryWarning", "**Clé à renouveler sous 30 jours** · Ouvrir Polyconnect.")]:
            if key in ids:
                status.append({"type": "conditional", "conditions": [condition(key, "on")],
                               "card": note(message)})
        if online in ids:
            status.append({"type": "conditional", "conditions": [*normal, condition(online, "off")],
                           "card": note("**Installation hors ligne** · Vérifiez l’alimentation et la connexion si la PAC n’est pas en hivernage.")})
        if ready in ids and online in ids:
            status.append({"type": "conditional", "conditions": [
                *normal, condition(online, "on"), condition(ready, "off")],
                "card": note("**En attente de mesures récentes** · Le pilotage est suspendu.")})
        section("Piscine", "pool", status)
        temps = [("waterInTemperature", "Entrée eau", "waves-arrow-right", "blue"),
                 ("waterOutTemperature", "Sortie eau", "waves-arrow-left", "teal"),
                 ("ambientTemperature", "Air extérieur", "weather-partly-cloudy", "amber"),
                 ("targetTemperature", "Consigne", "thermometer-check", "deep-orange")]
        if ready in ids:
            section("Dernières valeurs connues", "history", [
                note("Valeurs mémorisées, hors temps réel. Une valeur inconnue indique l’absence de mesure enregistrée."),
                *[tile("sensor.last" + k, n, i, c) for k, n, i, c in temps]],
                [condition(ready, "on", True)])
        section("Températures", "thermometer-water",
                [tile("sensor." + k, n, i, c) for k, n, i, c in temps], live)
        controls = []
        if "climate.thermostat" in ids:
            controls.append({"type": "thermostat", "entity": ids["climate.thermostat"],
                             "name": "Eau de la piscine", "features": [{"type": "climate-hvac-modes"}]})
        controls.append(rows([("switch.isOn", "Marche / arrêt"), ("select.mode", "Mode"),
                              ("select.powerMode", "Régulation"),
                              ("number.targetTemperature", "Consigne"),
                              ("number.solarLowThreshold", "Seuil solaire bas"),
                              ("number.solarHighThreshold", "Seuil solaire haut")]))
        section("Pilotage", "tune", controls, live)
        section("Fonctionnement", "heat-pump", [
            tile("binary_sensor.isOn", "En marche", "power", "green"),
            tile("binary_sensor.isFlowing", "Débit", "water", "blue"),
            tile("binary_sensor.isDefrosting", "Dégivrage", "snowflake", "cyan"),
            tile("sensor.activeAlarmCount", "Alarmes", "bell-outline", "amber"),
            rows([("sensor.mode", "Mode"), ("sensor.powerMode", "Régulation")])], live)
        lines = [{"entity": ids["sensor." + k], "name": n} for k, n, _, _ in temps
                 if "sensor." + k in ids]
        if lines:
            section("Températures sur 24 h", "chart-line", [
                {"type": "history-graph", "hours_to_show": 24, "entities": lines}], live)
        section("Polyconnect", "cloud-outline", [
            tile("sensor.apiUsed", "Appels utilisés", "api", "blue"),
            tile("sensor.apiRemaining", "Restants", "counter", "green"),
            rows([("sensor.apiLimit", "Plafond quotidien"), ("sensor.keyExpiresAt", "Expiration de la clé")])])
        views.append({"title": title, "path": f"pac-{number}", "icon": "mdi:pool",
                      "type": "sections", "max_columns": 2, "sections": sections})
    return {"title": "PAC", "views": views}
