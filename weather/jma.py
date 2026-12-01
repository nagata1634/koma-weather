# SPDX-FileCopyrightText: 2026 nagata1634
# SPDX-License-Identifier: MIT
"""気象庁の予報を、駒が使う形にそろえる（取得と変換だけ。表示も保存もしない）。出典: 気象庁ホームページ。
公式の API ではないので、形が違えば例外にして、呼ぶ側が前の分と「取得できず」を出す。"""
import functools
import json
import urllib.request
from datetime import datetime, timedelta, timezone

JST = timezone(timedelta(hours=9))
BASE = "https://www.jma.go.jp/bosai"


def get(path):
    req = urllib.request.Request(BASE + path, headers={"User-Agent": "koma-weather (personal desktop widget)"})
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.load(r)


def kind(code):
    """天気コード → 絵の種類（s 晴れ・p 晴れとくもり・c くもり・r 雨・w 雪）"""
    n = int(code)
    if n in (100, 123, 124, 130, 131):
        return "s"
    if 100 <= n < 200:
        return "w" if n in (104, 105, 115, 116, 117, 160, 170, 181) else "r" if n in (102, 103, 106, 107, 108, 112, 113, 114, 118, 119, 120, 121, 122, 125, 126, 127, 128, 140) else "p"
    if 200 <= n < 300:
        return "w" if n in (204, 205, 215, 216, 217, 228, 229, 230, 250, 260, 270, 281) else "p" if n in (201, 210, 211, 223) else "c" if n in (200, 209, 231) else "r"
    if 300 <= n < 400:
        return "r"
    if 400 <= n < 500:
        return "w"
    raise ValueError(f"weather code {code}")


WORD = {"晴れ": "s", "くもり": "c", "雨": "r", "雪": "w", "雨または雪": "w", "みぞれ": "w"}


def num(s):
    return int(s) if s not in ("", None) else None


def pick(items, code, key="code"):
    return next(a for a in items if a["area"][key] == code)


def weekly(doc, area, point):
    """一週間: [{date, kind, code, pop, reliability, min, max}]（今日を含まない。明日の信頼度は空のことがある）"""
    w = doc[1]["timeSeries"]
    a = pick(w[0]["areas"], area)
    t = pick(w[1]["areas"], point)
    out = []
    for i, d in enumerate(w[0]["timeDefines"]):
        out.append({"date": d[:10], "kind": kind(a["weatherCodes"][i]), "code": a["weatherCodes"][i], "pop": num(a["pops"][i]),
                    "reliability": a["reliabilities"][i], "min": num(t["tempsMin"][i]), "max": num(t["tempsMax"][i])})
    return out


def days(doc, region):
    """今日〜明後日の言葉の予報と、6 時間ごとの降水確率"""
    ts = doc[0]["timeSeries"]
    a, p = pick(ts[0]["areas"], region), pick(ts[1]["areas"], region)
    return ([{"date": d[:10], "kind": kind(c), "text": " ".join(x.replace("　", " ").split())} for d, c, x in zip(ts[0]["timeDefines"], a["weatherCodes"], (a["weathers"]))],
            [{"at": d, "pop": num(v)} for d, v in zip(ts[1]["timeDefines"], p["pops"])])


def fill_first(week, doc, pops, point_order):
    """週間の 1 日目（明日）は降水確率と気温が空なので、短期予報で埋める。気温は 0 時＝最低・9 時＝最高。地点は区域と同じ並び"""
    for w in week:
        if w["pop"] is None:
            day = [p["pop"] for p in pops if p["at"][:10] == w["date"] and p["pop"] is not None]
            w["pop"] = max(day) if day else None
        if w["min"] is None or w["max"] is None:
            ts = doc[0]["timeSeries"][2]
            areas = ts["areas"]
            t = areas[min(point_order, len(areas) - 1)]["temps"]
            for d, v in zip(ts["timeDefines"], t):
                if d[:10] == w["date"]:
                    w["min" if d[11:13] == "00" else "max"] = num(v)
    return week


def hours(doc, pops):
    """3 時間ごと: [{at, kind, temp, pop}]。pop は 6 時間の枠から"""
    a, p = doc["areaTimeSeries"], doc["pointTimeSeries"]
    temps = {t["dateTime"]: v for t, v in zip(p["timeDefines"], p["temperature"])}
    out = []
    for t, w in zip(a["timeDefines"], a["weather"]):
        at = datetime.fromisoformat(t["dateTime"])
        pop = next((x["pop"] for x in pops if datetime.fromisoformat(x["at"]) <= at < datetime.fromisoformat(x["at"]) + timedelta(hours=6)), None)
        out.append({"at": t["dateTime"], "kind": WORD[w], "text": w, "temp": temps.get(t["dateTime"]), "pop": pop})
    if not out:
        raise ValueError("no hours")
    return out


def next_change(hs, now):
    """次に天気の種類が変わる時刻（過ぎた枠は見ない）。無ければ None"""
    ahead = [h for h in hs if datetime.fromisoformat(h["at"]) + timedelta(hours=3) > now]
    for a, b in zip(ahead, ahead[1:]):
        if a["kind"] != b["kind"]:
            return {"at": b["at"], "from": a["kind"], "to": b["kind"]}
    return None


def collect(office, region, week_area, week_point, temp_point=None, now=None):
    now = now or datetime.now(JST)
    f, h = get(f"/forecast/data/forecast/{office}.json"), get(f"/jmatile/data/wdist/VPFD/{region}.json")
    ds, pops = days(f, region)
    hs = hours(h, pops)
    points = [a["area"]["code"] for a in f[0]["timeSeries"][2]["areas"]]
    order = points.index(temp_point) if temp_point in points else 0
    return {"source": "気象庁", "credit": "気象庁ホームページの予報を加工して作成", "credit_url": "https://www.jma.go.jp/bosai/forecast/", "tz": "Asia/Tokyo", "issued": f[0]["reportDatetime"], "office": f[0]["publishingOffice"], "point": h["pointTimeSeries"].get("pointNameJP"),
            "days": ds, "hours": hs, "week": fill_first(weekly(f, week_area, week_point), f, pops, order), "change": next_change(hs, now)}


@functools.lru_cache(maxsize=1)
def regions():
    """選べる区域 [{code, name, office, office_name}]"""
    a = get("/common/const/area.json")
    return [{"code": c, "name": v["name"], "office": v["parent"], "office_name": a["offices"][v["parent"]]["name"]} for c, v in a["class10s"].items()]


# 予報のファイルが別の官署の名前で出る所
FILES = {"014030": "014100", "460040": "460100"}


def collect_region(region, office=None, now=None):
    """区域だけから。週間の区域と地点は、番号が合えばそれ、無ければ並びの最初"""
    office = office or next(r["office"] for r in regions() if r["code"] == region)
    f = get(f"/forecast/data/forecast/{FILES.get(office, office)}.json")
    ts = f[1]["timeSeries"]
    areas = [a["area"]["code"] for a in ts[0]["areas"]]
    i = next((n for n, c in enumerate(areas) if c in (region, office)), 0)
    points = [a["area"]["code"] for a in ts[1]["areas"]]
    return collect(FILES.get(office, office), region, areas[i], points[min(i, len(points) - 1)], now=now)
