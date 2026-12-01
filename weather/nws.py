# SPDX-FileCopyrightText: 2026 nagata1634
# SPDX-License-Identifier: MIT
"""アメリカ国立気象局（米国と属領だけ・鍵なし）。2 回に分けて取る: 場所 → 時間ごと"""
from datetime import datetime
from zoneinfo import ZoneInfo
from common import from_hours, get, point


def kind(icon):
    """絵の URL の語から。例 .../land/day/rain_showers,20/tsra,40?size=small"""
    words = [p.split(",")[0] for p in icon.split("?")[0].split("/") if p][-2:]
    words = [w for w in words if w not in ("day", "night")]
    k = [_one(w) for w in words]
    return next((x for x in "wrcps" if x in k), "c")


def _one(w):
    if any(x in w for x in ("snow", "sleet", "fzra", "blizzard")):
        return "w"
    if any(x in w for x in ("rain", "tsra", "tornado", "hurricane", "tropical")):
        return "r"
    return {"skc": "s", "few": "s", "sct": "p", "bkn": "c", "ovc": "c", "hot": "s", "cold": "s"}.get(w.replace("wind_", ""), "c")


def shape(doc, tzname, now=None):
    hours = []
    for p in doc["properties"]["periods"]:
        t = p["temperature"]
        if p["temperatureUnit"] == "F":
            t = (t - 32) * 5 / 9
        mph = [float(x) for x in p["windSpeed"].split() if x.replace(".", "").isdigit()]
        hours.append({"at": p["startTime"], "kind": kind(p["icon"]), "text": None, "temp": round(t), "pop": p["probabilityOfPrecipitation"]["value"],
                      "wind": round(max(mph) * 0.44704, 1) if mph else None, "humidity": (p.get("relativeHumidity") or {}).get("value")})
    return from_hours("NWS", "National Weather Service", "https://www.weather.gov/", ZoneInfo(tzname), hours, now)


def collect(place):
    la, lo = point(place)
    p = get(f"https://api.weather.gov/points/{la:g},{lo:g}")["properties"]
    return shape(get(p["forecastHourly"]), p["timeZone"])
