from datetime import datetime, timedelta, timezone
from advice import advice
Z = timezone(timedelta(hours=9)); t0 = datetime(2026, 12, 1, 6, tzinfo=Z)
def H(*rows): return {"hours": [{"at": (t0 + timedelta(hours=h)).isoformat(), "kind": k, "temp": t, "pop": p} for h, k, t, p in rows]}
a = advice(H(*[(h, "s", 10, 0) for h in range(0, 24)]), t0 + timedelta(hours=1)); assert (a["umbrella"], a["wear"], a["laundry"], a["laundry_day"]) == ("no", "coat", "out", "today")
a = advice(H(*[(h, "r" if h > 5 else "c", 3, 60 if h > 5 else 10) for h in range(0, 24)]), t0); assert (a["umbrella"], a["wear"], a["laundry"]) == ("yes", "heavy", "in")
a = advice(H(*[(h, "c", 20, 30) for h in range(0, 48)]), t0 + timedelta(hours=13)); assert (a["umbrella"], a["wear"], a["laundry"], a["laundry_day"]) == ("maybe", "long", "maybe", "tomorrow")
a = advice({"hours": []}, t0); assert a["umbrella"] is None and a["wear"] is None and a["laundry"] is None
a = advice(H((0, "s", None, None)), t0); assert a["umbrella"] == "no" and a["wear"] is None
print("判断も合格")
