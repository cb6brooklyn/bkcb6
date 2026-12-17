"""Fill "upcoming" on every Council Member in app/data/civic/officials.json from
data/civic-calendar/council.json (the Council's Legistar calendar): each Stated
Meeting, where the full Council votes, and each hearing of a committee the member
sits on. Past dates drop off on every run."""
import datetime, json, re

OFF = "app/data/civic/officials.json"
CAL = "data/civic-calendar/council.json"

def main():
    today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-5))).strftime("%Y-%m-%d")
    officials = json.load(open(OFF, encoding="utf-8"))
    cal = json.load(open(CAL, encoding="utf-8"))["events"]
    n = 0
    for o in officials:
        if o.get("type") != "council":
            continue
        comm = {c.get("name", "") for c in o.get("committees", [])}
        up = []
        for day, evs in sorted(cal.items()):
            if day < today:
                continue
            for e in evs:
                lab = e.get("label", "")
                if e.get("status") in ("Deferred", "Cancelled"):
                    continue
                if lab == "City Council Stated Meeting":
                    t = "Full Council vote (Stated Meeting)"
                elif lab in comm:
                    t = lab + " hearing"
                else:
                    continue
                where = ", ".join(x for x in [e.get("time", ""), re.sub(r"\s{2,}.*", "", e.get("location", ""))] if x)
                up.append({"d": day, "t": t, "w": where, "u": e.get("href", "")})
        if up or o.get("upcoming"):
            o["upcoming"] = up
            n += 1
    with open(OFF, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(officials, ensure_ascii=False, separators=(",", ":")))
    print("council members with upcoming dates:", n)

if __name__ == "__main__":
    main()
