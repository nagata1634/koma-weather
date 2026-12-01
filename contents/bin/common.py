# SPDX-FileCopyrightText: 2026 nagata1634
# SPDX-License-Identifier: MIT
"""取得元どうしで共有する形。どの取得元も result() の形を返す。種類は s 晴れ・p 晴れとくもり・c くもり・r 雨・w 雪"""
import json
import urllib.parse
import urllib.request
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

AGENT = "koma-weather (desktop widget)"


def get(url, agent=AGENT, **q):
    full = url + ("?" + urllib.parse.urlencode(q) if q else "")
    with urllib.request.urlopen(urllib.request.Request(full, headers={"User-Agent": agent}), timeout=20) as r:
        return json.load(r)


def point(place):
    """外へ送る位置は約 1km に丸める"""
    return round(float(place["lat"]), 2), round(float(place["lon"]), 2)


def change(hours):
    return next(({"at": b["at"], "from": a["kind"], "to": b["kind"]} for a, b in zip(hours, hours[1:]) if a["kind"] != b["kind"]), None)


WORST = "spcrw"


def by_day(hours, span=1):
    """時間ごと → 日ごと。気温は出そろった時刻から。絵は昼（6〜18 時）に一番長い種類、雨・雪が 3 時間以上ならそれ"""
    days = {}
    for h in hours:
        days.setdefault(h["at"][:10], []).append(h)
    out = []
    for d, hs in sorted(days.items()):
        noon = [h for h in hs if 6 <= int(h["at"][11:13]) < 18] or hs
        count = {k: sum(h.get("span", span) for h in noon if h["kind"] == k) for k in WORST}
        wet = [k for k in "wr" if count[k] >= 3]
        temps = [h["temp"] for h in hs]
        pops = [h["pop"] for h in hs if h["pop"] is not None]
        out.append({"date": d, "kind": wet[0] if wet else max(WORST, key=lambda k: count[k]), "pop": max(pops) if pops else None,
                    "reliability": "", "min": min(temps), "max": max(temps), "full": sum(h.get("span", span) for h in hs) >= 18})
    return out


def result(source, credit, url, tz, hours, days, now, **more):
    """days は今日を含む日ごと。足りない日（一部しか無い日）は週間に入れない"""
    if not hours:
        raise ValueError("no hours")
    today = now.astimezone(tz).date().isoformat()
    return {"source": source, "credit": credit, "credit_url": url, "tz": str(tz), "days": [d for d in days if d["date"] == today],
            "hours": hours[:48], "week": [d for d in days if d["date"] > today and d.get("full", True)][:7], "change": change(hours), **more}


def from_hours(source, credit, url, tz, hours, now=None, **more):
    """時間ごとしか無い取得元用。日ごとは自分でまとめる"""
    now = now or datetime.now(tz)
    ahead = [h for h in hours if datetime.fromisoformat(h["at"]) + timedelta(hours=h.get("span", 1)) > now]
    return result(source, credit, url, tz, ahead, by_day(hours), now, **more)
