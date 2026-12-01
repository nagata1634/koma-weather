# SPDX-FileCopyrightText: 2026 nagata1634
# SPDX-License-Identifier: MIT
import json, sys
from datetime import datetime, timedelta
import jma
f = jma.get("/forecast/data/forecast/130000.json")
wa, wp = f[1]["timeSeries"][0]["areas"][0]["area"]["code"], f[1]["timeSeries"][1]["areas"][0]["area"]["code"]
tp = next(a["area"]["code"] for a in f[0]["timeSeries"][2]["areas"] if a["area"]["name"] == "東京")
d = jma.collect("130000", "130010", wa, wp, tp)
print(d["issued"][:16], d["office"], "地点", d["point"], "| 時間帯", len(d["hours"]), "| 週", len(d["week"]), "| 次の変化", d["change"])
for h in d["hours"][:5]: print("  ", h["at"][5:16], h["text"], h["temp"], h["pop"])
for w in d["week"]: print("  ", w["date"], w["kind"], w["pop"], w["reliability"], w["min"], w["max"])
assert all(w["pop"] is not None and w["max"] is not None for w in d["week"])
assert len(d["week"]) == 7 and all(h["temp"] is not None for h in d["hours"])
now = datetime(2026, 12, 1, 16, tzinfo=jma.JST)
hs = [{"at": (datetime(2026, 12, 1, 12, tzinfo=jma.JST) + timedelta(hours=3 * i)).isoformat(), "kind": k, "text": k} for i, k in enumerate("scccr")]
assert jma.next_change(hs, now)["to"] == "r" and jma.next_change(hs[1:4], now) is None
for c in ("100", "101", "112", "200", "201", "202", "300", "313", "400"): jma.kind(c)
# ほかの県でも形が同じか
bad = []
for office, region in (("140000", "140010"), ("230000", "230010"), ("270000", "270000"), ("016000", "016010"), ("471000", "471010")):
    try:
        g = jma.get(f"/forecast/data/forecast/{office}.json")
        jma.collect(office, region, g[1]["timeSeries"][0]["areas"][0]["area"]["code"], g[1]["timeSeries"][1]["areas"][0]["area"]["code"])
    except Exception as e: bad.append((office, type(e).__name__, str(e)[:60]))
print("ほかの県の失敗", bad)
