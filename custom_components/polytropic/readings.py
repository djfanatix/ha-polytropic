"""Keep offline snapshots separate from current readings."""
from datetime import datetime, timezone

TEMPS = ("waterInTemperature", "waterOutTemperature", "ambientTemperature", "targetTemperature")


def parse(value):
    try:
        dt = datetime.fromisoformat(value)
        return dt if dt.tzinfo else None
    except (TypeError, ValueError):
        return None


def fresh(state):
    dt = parse(state.get("readingDate"))
    return bool(state.get("online") is True and dt and
                -120 <= (datetime.now(timezone.utc) - dt).total_seconds() <= 1200)


def quota_fields(payload):
    calls = payload["calls"]
    return {"apiUsed": calls["used"], "apiLimit": calls["limit"],
            "apiRemaining": max(0, calls["limit"] - calls["used"]),
            "keyExpiresAt": payload.get("keyExpiresAt")}


def merge_readings(states, devices, previous, quota):
    data, cache = {}, {}
    for uid in devices:
        state = states.get(uid, {})
        saved = previous.get(uid, {})
        stamp = parse(state.get("readingDate"))
        old = parse(saved.get("readingDate"))
        if stamp and (not old or stamp >= old) and any(state.get(k) is not None for k in TEMPS):
            saved = {k: state.get(k) for k in (*TEMPS, "readingDate")}
        if saved:
            cache[uid] = saved
        if state:
            data[uid] = {**state, **quota, "lastReading": saved.get("readingDate"),
                         "recent": fresh(state),
                         **{"last" + k: saved.get(k) for k in TEMPS}}
    return data, cache


def expiry_warning(value):
    expiry = parse(value)
    if expiry is None:
        return None
    return (expiry - datetime.now(timezone.utc)).total_seconds() <= 30 * 86400
