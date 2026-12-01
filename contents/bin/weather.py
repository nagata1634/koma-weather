# SPDX-FileCopyrightText: 2026 nagata1634
# SPDX-License-Identifier: MIT
"""場所に合う取得元を選ぶ。1 つ駄目なら次へ。全部駄目なら例外（呼ぶ側が前の分と「取得できず」を出す）。
場所: {"lat", "lon"} か {"jma": 区域番号}。任意: "country"（JP・US・DE は自国の気象局が先）、"tz"、"contact"（MET Norway 用）、"use"（順番を自分で決める）
足すときは、collect(place) が common.result() の形を返すファイルを作り、ALL に 1 行足す。"""
import bright_sky
import jma
import met_norway
import nws
import open_meteo

ALL = {
    "jma": lambda p: jma.collect_region(p["jma"]),
    "nws": nws.collect,
    "bright-sky": bright_sky.collect,
    "met-norway": met_norway.collect,
    "open-meteo": open_meteo.collect,
}
HOME = {"JP": "jma", "US": "nws", "DE": "bright-sky"}


def order(place):
    if place.get("use"):
        return [n for n in place["use"] if n in ALL]
    first = ["jma"] if place.get("jma") else []
    home = HOME.get(place.get("country"))
    out = first + ([home] if home and home != "jma" else [])
    if place.get("lat") is not None and place.get("lon") is not None:
        out.append("open-meteo")
        if place.get("contact"):
            out.append("met-norway")
    return out


def collect(place):
    failed = []
    for name in order(place):
        try:
            d = ALL[name](place)
            d["failed"] = failed
            return d
        except Exception as e:  # 1 つ駄目でも次へ
            failed.append(f"{name}: {type(e).__name__}")
    raise RuntimeError("、".join(failed) or "場所が無い")
