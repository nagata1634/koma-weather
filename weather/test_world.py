# SPDX-FileCopyrightText: 2026 nagata1634
# SPDX-License-Identifier: MIT
import sys, time
from datetime import datetime
import jma, open_meteo, weather, nws, bright_sky, met_norway, common
keys = {"source", "credit", "credit_url", "tz", "days", "hours", "week", "change"}
cities = {"東京": (35.68, 139.77), "ロンドン": (51.5, -0.13), "ニューヨーク": (40.71, -74.0), "サンパウロ": (-23.55, -46.63), "シドニー": (-33.87, 151.2), "カトマンズ": (27.7, 85.3), "レイキャビク": (64.15, -21.9), "オークランド": (-36.85, 174.76), "トロムソ": (69.65, 18.96), "南極点近く": (-89.0, 0), "日付変更線": (-17.0, 179.9)}
for n, (la, lo) in cities.items():
    d = weather.collect({"lat": la, "lon": lo, "use": ["open-meteo"]})
    assert keys <= set(d) and len(d["week"]) == 7 and len(d["hours"]) >= 24 and len(d["days"]) == 1, (n, len(d["week"]), len(d["days"]))
    assert d["week"][0]["date"] > d["days"][0]["date"] and all(datetime.fromisoformat(h["at"]).tzinfo for h in d["hours"])
    print(n, d["tz"], d["hours"][0]["at"][5:16], d["hours"][0]["kind"], d["hours"][0]["temp"], "次", d["change"] and d["change"]["to"])
assert weather.collect({"jma": "999999", "lat": 35.68, "lon": 139.77})["failed"] and weather.collect({"jma": "130010"})["source"] == "気象庁"
try: weather.collect({}); assert False
except RuntimeError: pass
print("地名", [(x["name"], x["country"]) for x in open_meteo.search("Paris", "en")[:2]], [(x["name"], x["country"]) for x in open_meteo.search("札幌")[:1]])
for n, p, want in (("アメリカ", {"lat": 40.71, "lon": -74.01, "country": "US"}, "NWS"), ("ハワイ", {"lat": 21.31, "lon": -157.86, "country": "US"}, "NWS"), ("ドイツ", {"lat": 52.52, "lon": 13.4, "country": "DE"}, "Bright Sky"), ("フランス", {"lat": 48.86, "lon": 2.35, "country": "FR"}, "Open-Meteo"), ("日本", {"jma": "130010", "lat": 35.68, "lon": 139.77, "country": "JP"}, "気象庁")):
    d = weather.collect(p); o = weather.collect({**p, "use": ["open-meteo"]})
    assert d["source"] == want and not d["failed"] and keys <= set(d), (n, d["source"], d["failed"])
    print(n, d["source"], d["tz"], "週", len(d["week"]), "時", len(d["hours"]), "明日", d["week"][0]["min"], d["week"][0]["max"], "| Open-Meteo", o["week"][0]["min"], o["week"][0]["max"])
    assert len(d["week"]) >= 5
for f, pairs in ((nws.kind, {"https://api.weather.gov/icons/land/day/rain_showers,20/tsra,40?size=small": "r", "https://api.weather.gov/icons/land/night/skc?size=small": "s", "https://x/icons/land/day/wind_bkn?s": "c", "https://x/icons/land/day/sct/snow,30": "w"}), (met_norway.kind, {"clearsky_day": "s", "lightrainshowers_night": "r", "fog": "c", "heavysleet": "w", "partlycloudy_day": "p"})):
    for a, b in pairs.items(): assert f(a) == b, (a, f(a))
from zoneinfo import ZoneInfo
from datetime import timedelta, timezone
t0 = datetime(2026, 12, 1, 0, tzinfo=timezone.utc)
def ser(h, k): return {"time": (t0 + timedelta(hours=h)).strftime("%Y-%m-%dT%H:%M:%SZ"), "data": {"instant": {"details": {"air_temperature": h % 20, "wind_speed": 3.0}}, k: {"summary": {"symbol_code": "rain"}, "details": {}}}}
m = met_norway.shape({"properties": {"timeseries": [ser(h, "next_1_hours") for h in range(48)] + [ser(h, "next_6_hours") for h in range(48, 216, 6)]}}, ZoneInfo("UTC"), t0)
assert len(m["week"]) == 7 and m["hours"][0]["pop"] is None and m["week"][0]["kind"] == "r"
d = weather.collect({"lat": 48.86, "lon": 2.35, "use": ["met-norway", "open-meteo"]}); assert d["source"] == "Open-Meteo" and d["failed"]  # 連絡先なしでは使わない
d = weather.collect({"lat": 48.86, "lon": 2.35, "use": ["nws", "open-meteo"]}); assert d["source"] == "Open-Meteo" and d["failed"]  # 範囲外は次へ
for q, a in (("札幌", "北海道"), ("横浜", "神奈川県"), ("大阪", "大阪府"), ("名古屋", "愛知県"), ("London", None)):
    r = open_meteo.search(q); assert r and (not a or r[0]["admin"] == a), (q, r[:2])
print("東京", [(x["name"], x["admin"]) for x in open_meteo.search("東京")[:2]])
print("取得元も合格")
if "--japan" in sys.argv:
    bad, ok = [], 0
    rs = jma.regions()
    for r in rs:
        try:
            d = jma.collect_region(r["code"], r["office"]); assert len(d["week"]) == 7 and d["hours"]; ok += 1
        except Exception as e: bad.append((r["code"], r["office_name"], r["name"], type(e).__name__, str(e)[:40]))
        time.sleep(.15)
    print("日本", ok, "/", len(rs)); [print("  NG", b) for b in bad]
