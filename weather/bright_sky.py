# SPDX-FileCopyrightText: 2026 nagata1634
# SPDX-License-Identifier: MIT
"""Bright Sky（ドイツ気象局 DWD の公開データ・ドイツ周辺・鍵なし）"""
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from common import from_hours, get, point

KIND = {"clear-day": "s", "clear-night": "s", "partly-cloudy-day": "p", "partly-cloudy-night": "p", "cloudy": "c", "fog": "c", "wind": "c",
        "rain": "r", "thunderstorm": "r", "hail": "r", "sleet": "w", "snow": "w"}


def collect(place, now=None):
    tz = ZoneInfo(place.get("tz") or "Europe/Berlin")
    now = now or datetime.now(tz)
    la, lo = point(place)
    d = get("https://api.brightsky.dev/weather", lat=la, lon=lo, tz=str(tz), date=now.date().isoformat(), last_date=(now.date() + timedelta(days=9)).isoformat())
    hours = [{"at": w["timestamp"], "kind": KIND.get(w["icon"], "c"), "text": None, "temp": round(w["temperature"]), "pop": w["precipitation_probability"],
              "wind": round(w["wind_speed"] / 3.6, 1) if w["wind_speed"] is not None else None, "humidity": w["relative_humidity"]}
             for w in d["weather"] if w["temperature"] is not None and w["icon"]]
    return from_hours("Bright Sky", "Deutscher Wetterdienst (DWD)", "https://brightsky.dev/", tz, hours, now)
