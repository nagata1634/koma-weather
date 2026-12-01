import time
import jma, jma_warning as w
def rep(t, *items): return {"reportDatetime": t, "warning": {"class10Items": [{"areaCode": a, "kinds": [dict(zip(("status", "code"), k))]} for a, *k in items], "class20Items": []}}
doc = [rep("2026-12-01T10", ("A", "解除", "15")), rep("2026-12-01T09", ("A", "発表", "15")), rep("2026-12-01T08", ("A", "継続", "03"), ("B", "発表", "14")), rep("2026-12-01T07", ("A", "発表警報・注意報はなし")), rep("2026-12-01T06", ("A", "発表", "33")), rep("2026-12-01T05", ("A", "発表", "99"))]
assert [(x["code"], x["level"]) for x in w.active(doc, "A")] == [("33", 3), ("03", 2), ("99", 0)]
assert [x["name"] for x in w.active(doc, "B")] == ["雷"] and w.active(doc, "C") == []
offices, n, bad, unknown = {}, 0, [], set()
for r in jma.regions(): offices.setdefault(r["office"], r["code"])
for o, a in offices.items():
    try:
        for x in w.collect(o, a): n += 1; unknown |= {x["code"]} if x["name"].startswith("番号") else set()
    except Exception as e: bad.append((o, type(e).__name__))
    time.sleep(.1)
print("官署", len(offices), "発表中", n, "失敗", bad, "知らない番号", sorted(unknown))
