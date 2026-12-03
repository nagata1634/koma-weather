# SPDX-FileCopyrightText: 2026 nagata1634
# SPDX-License-Identifier: MIT
"""駒から呼ぶ入口。答えは JSON 1 行。引数は encodeURIComponent した JSON か文字。
  cli.py get '<場所の JSON>'    予報（25 分は控えを使う。取れなければ古い控えに stale を付ける）
  cli.py search '<地名>'        場所の候補
  cli.py where '<{lat, lon}>'   現在地の地名（OpenStreetMap の Nominatim に、約 1km に丸めた位置だけを送る。
                                同じ場所は 30 日控えを使い、問い合わせない）
"""
import hashlib
import json
import os
import sys
import time
import urllib.parse
from datetime import datetime

import advice
import open_meteo
import weather

FRESH = 25 * 60
KEEP = 24 * 3600


def cache_path(key):
    base = os.path.join(os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache"), "koma")
    os.makedirs(base, mode=0o700, exist_ok=True)
    return os.path.join(base, f"weather-{hashlib.sha256(key.encode()).hexdigest()[:16]}.json")


def get(place):
    path = cache_path(json.dumps(place, sort_keys=True))
    old, age = None, None
    try:
        with open(path) as f:
            old = json.load(f)
        age = time.time() - os.path.getmtime(path)
    except (OSError, ValueError):
        old = None
    if old is not None and 0 <= age < FRESH:
        return old
    try:
        d = weather.collect(place)
    except Exception as e:
        if old is not None and 0 <= age < KEEP:
            return {**old, "stale": int(age // 60)}
        return {"error": str(e)[:200]}
    d["fetched"] = datetime.now().astimezone().isoformat(timespec="minutes")
    with open(path + ".tmp", "w") as f:
        json.dump(d, f, ensure_ascii=False)
    os.replace(path + ".tmp", path)
    return d


WHERE = "https://nominatim.openstreetmap.org/reverse"
NAME_KEEP = 30 * 24 * 3600


def where(place):
    """市区町村の名前。日本なら「静岡県 磐田市」のように都道府県も付ける"""
    import common
    lat, lon = common.point(place)
    path = cache_path(f"where:{lat:.2f},{lon:.2f}")
    try:
        if time.time() - os.path.getmtime(path) < NAME_KEEP:
            with open(path) as f:
                return json.load(f)
    except (OSError, ValueError):
        pass
    d = common.get(WHERE, format="jsonv2", lat=f"{lat:.2f}", lon=f"{lon:.2f}", zoom=10, layer="address", **{"accept-language": "ja"})
    a = d.get("address", {})
    town = a.get("city") or a.get("town") or a.get("village") or a.get("municipality") or a.get("county") or ""
    area = a.get("province") or a.get("state") or ""
    name = " ".join(x for x in (area, town) if x) or (d.get("display_name") or "").split(",")[0].strip()
    out = {"name": name[:40]}
    with open(path + ".tmp", "w") as f:
        json.dump(out, f, ensure_ascii=False)
    os.replace(path + ".tmp", path)
    return out


def main():
    what, text = sys.argv[1], urllib.parse.unquote(sys.argv[2])
    try:
        fixture = os.environ.get("KOMA_WEATHER_FIXTURE")  # 試験用
        if what == "search":
            out = {"places": open_meteo.search(text[:80])}
        elif what == "where":
            out = where(json.loads(text))
        else:
            if fixture:
                with open(fixture) as f:
                    out = json.load(f)
            else:
                out = get(json.loads(text))
            if "hours" in out:
                now = datetime.fromisoformat(out["test_now"]) if out.get("test_now") else datetime.now(datetime.fromisoformat(out["hours"][0]["at"]).tzinfo)
                out["advice"] = advice.advice(out, now)
    except Exception as e:
        out = {"error": f"{type(e).__name__}: {e}"[:200]}
    print(json.dumps(out, ensure_ascii=False))


main()
