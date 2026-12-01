# SPDX-FileCopyrightText: 2026 nagata1634
# SPDX-License-Identifier: MIT
"""予報から、今日の判断を出す（決まった式だけ）。言葉は駒が付ける"""
from datetime import datetime, timedelta


def advice(d, now):
    ahead = [h for h in d["hours"] if now - timedelta(hours=3) < datetime.fromisoformat(h["at"]) <= now + timedelta(hours=12)]
    pops = [h["pop"] for h in ahead if h["pop"] is not None]
    temps = [h["temp"] for h in ahead if h["temp"] is not None]
    out = {"umbrella": None, "wear": None, "laundry": None, "pop": max(pops) if pops else None, "low": min(temps) if temps else None}
    wet = any(h["kind"] in "rw" for h in ahead)
    if pops or ahead:
        top = max(pops) if pops else 0
        out["umbrella"] = "yes" if top >= 50 or wet else "maybe" if top >= 30 else "no"
    if temps:
        t = min(temps)
        out["wear"] = "heavy" if t < 5 else "coat" if t < 12 else "jacket" if t < 18 else "long" if t < 25 else "short"
    # 干す時間: 17 時より前なら今日、後なら明日の 9〜17 時
    day = now.date() if now.hour < 17 else now.date() + timedelta(days=1)
    dry = [h for h in d["hours"] if datetime.fromisoformat(h["at"]).date() == day and 9 <= datetime.fromisoformat(h["at"]).hour < 17]
    if dry:
        bad = any(h["kind"] in "rw" or (h["pop"] or 0) >= 50 for h in dry)
        so_so = any((h["pop"] or 0) >= 30 for h in dry) or all(h["kind"] == "c" for h in dry)
        out["laundry"] = "in" if bad else "maybe" if so_so else "out"
        out["laundry_day"] = "today" if day == now.date() else "tomorrow"
    return out
