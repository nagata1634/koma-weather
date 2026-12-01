# SPDX-FileCopyrightText: 2026 nagata1634
# SPDX-License-Identifier: MIT
"""気象庁の警報・注意報（取得と変換だけ）。発表は種類ごとに分かれて並び、地域ごとに code と status が入る。
いま出ているのは「code があり、status が解除・なしでないもの」。番号の名前が分からないものも捨てずに番号で出す。"""
import jma

# level: 1 注意報・2 警報・3 特別警報。15 強風・16 波浪は実際の発表文で確かめた。ほかの番号と、2026 年の新しい区分（危険警報など）は未確認
NAMES = {"02": "暴風雪", "03": "大雨", "04": "洪水", "05": "暴風", "06": "大雪", "07": "波浪", "08": "高潮",
         "10": "大雨", "12": "大雪", "13": "風雪", "14": "雷", "15": "強風", "16": "波浪", "17": "融雪", "18": "洪水", "19": "高潮",
         "20": "濃霧", "21": "乾燥", "22": "なだれ", "23": "低温", "24": "霜", "25": "着氷", "26": "着雪",
         "32": "暴風雪", "33": "大雨", "35": "暴風", "36": "大雪", "37": "波浪", "38": "高潮"}


def level(code):
    n = int(code)
    return 3 if 32 <= n <= 38 else 2 if n <= 8 else 1 if 10 <= n <= 26 else 0


def active(doc, area):
    """いま出ているもの [{code, name, level, status, at}]。重いものから"""
    out = {}
    for report in sorted(doc, key=lambda r: r["reportDatetime"]):
        w = report.get("warning") or {}
        for item in (w.get("class10Items") or []) + (w.get("class20Items") or []):
            if item["areaCode"] != area:
                continue
            for k in item["kinds"]:
                code, status = k.get("code"), k.get("status", "")
                if not code:
                    continue
                if "解除" in status or "なし" in status:
                    out.pop(code, None)
                else:
                    out[code] = {"code": code, "name": NAMES.get(code, f"番号 {code}"), "level": level(code) if code.isdigit() else 0, "status": status, "at": report["reportDatetime"]}
    return sorted(out.values(), key=lambda x: (-x["level"], x["code"]))


def collect(office, area):
    return active(jma.get(f"/warning/data/r8/{office}.json"), area)
