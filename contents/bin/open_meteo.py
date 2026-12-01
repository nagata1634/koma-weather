# SPDX-FileCopyrightText: 2026 nagata1634
# SPDX-License-Identifier: MIT
"""Open-Meteo（世界中）を、jma.py と同じ形にそろえる。非商用・1 日 1 万回未満。データは CC BY 4.0（出典の表示が要る）。"""
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from common import get, point, result

URL = "https://api.open-meteo.com/v1/forecast"
PLACES = "https://geocoding-api.open-meteo.com/v1/search"


def kind(code):
    """WMO コード → s 晴れ・p 晴れとくもり・c くもり・r 雨・w 雪"""
    n = int(code)
    if n in (0, 1):
        return "s"
    if n == 2:
        return "p"
    if n in (3, 45, 48):
        return "c"
    if n in (71, 73, 75, 77, 85, 86):
        return "w"
    if 51 <= n <= 67 or 80 <= n <= 82 or 95 <= n <= 99:
        return "r"
    raise ValueError(f"weather code {code}")


def search(name, lang="ja"):
    """地名 → 候補（人口の多い順）[{name, admin, country, lat, lon, tz}]。漢字は「市」「都」などを付けた形でも探す"""
    name = name.strip()
    tries = [name]
    if any("\u4e00" <= c <= "\u9fff" for c in name) and name[-1] not in "市区町村都府県":
        tries += [name + x for x in "市都町村"]
    found = {}
    for n in tries:
        for x in get(PLACES, name=n, count=10, language=lang, format="json").get("results", []):
            found[x["id"]] = x
    return [{"name": x["name"], "admin": x.get("admin1", ""), "country": x.get("country_code", ""), "lat": x["latitude"], "lon": x["longitude"], "tz": x.get("timezone")}
            for x in sorted(found.values(), key=lambda x: -(x.get("population") or 0))]


def shape(d, now=None):
    tz = ZoneInfo(d["timezone"])
    now = now or datetime.now(tz)
    h, day = d["hourly"], d["daily"]
    hours = []
    for i, t in enumerate(h["time"]):
        at = datetime.fromisoformat(t).replace(tzinfo=tz)
        if at + timedelta(hours=1) <= now or h["temperature_2m"][i] is None or h["weather_code"][i] is None:
            continue
        hours.append({"at": at.isoformat(), "kind": kind(h["weather_code"][i]), "text": None, "temp": round(h["temperature_2m"][i]),
                      "pop": h["precipitation_probability"][i], "wind": h["wind_speed_10m"][i], "humidity": h["relative_humidity_2m"][i]})
        if len(hours) == 48:
            break
    if not hours:
        raise ValueError("no hours")
    days = []
    for i, t in enumerate(day["time"]):
        if day["weather_code"][i] is None or day["temperature_2m_max"][i] is None:
            continue
        days.append({"date": t, "kind": kind(day["weather_code"][i]), "code": str(day["weather_code"][i]), "pop": day["precipitation_probability_max"][i],
                     "reliability": "", "min": round(day["temperature_2m_min"][i]), "max": round(day["temperature_2m_max"][i]),
                     "sunrise": day["sunrise"][i], "sunset": day["sunset"][i]})
    return result("Open-Meteo", "Weather data by Open-Meteo.com (CC BY 4.0)", "https://open-meteo.com/", tz, hours, days, now)


def collect(place, now=None):
    lat, lon = point(place)
    return shape(get(URL, latitude=lat, longitude=lon, timezone="auto", forecast_days=9,
                     hourly="temperature_2m,weather_code,precipitation_probability,wind_speed_10m,relative_humidity_2m",
                     daily="weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max,sunrise,sunset", wind_speed_unit="ms"), now)
