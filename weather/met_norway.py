# SPDX-FileCopyrightText: 2026 nagata1634
# SPDX-License-Identifier: MIT
"""MET Norway（世界・鍵なし）。問い合わせ元の連絡先を名乗る決まりがあるので、place["contact"] を書いた人だけ使える"""
from datetime import datetime
from zoneinfo import ZoneInfo
from common import from_hours, get, point


def kind(symbol):
    s = symbol.split("_")[0]
    if "snow" in s or "sleet" in s:
        return "w"
    if "rain" in s:
        return "r"
    return {"clearsky": "s", "fair": "s", "partlycloudy": "p"}.get(s, "c")


def shape(doc, tz, now=None):
    hours = []
    for t in doc["properties"]["timeseries"]:
        d = t["data"]
        span = 1 if "next_1_hours" in d else 6 if "next_6_hours" in d else 0
        if not span:
            continue
        n, i = d[f"next_{span}_hours"], d["instant"]["details"]
        at = datetime.fromisoformat(t["time"].replace("Z", "+00:00")).astimezone(tz)
        hours.append({"at": at.isoformat(), "kind": kind(n["summary"]["symbol_code"]), "text": None, "temp": round(i["air_temperature"]), "span": span,
                      "pop": n.get("details", {}).get("probability_of_precipitation"), "wind": i.get("wind_speed"), "humidity": i.get("relative_humidity")})
    return from_hours("MET Norway", "MET Norway (CC BY 4.0)", "https://www.met.no/", tz, hours, now)


def collect(place):
    if not place.get("contact") or not place.get("tz"):
        raise ValueError("contact and tz are needed")
    la, lo = point(place)
    return shape(get("https://api.met.no/weatherapi/locationforecast/2.0/complete", agent=f"koma-weather {place['contact']}", lat=la, lon=lo), ZoneInfo(place["tz"]))
