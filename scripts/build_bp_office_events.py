"""data/civic-calendar/bp-office.json: upcoming events posted on the Brooklyn Borough
President's own calendar (brooklynbp.nyc.gov, The Events Calendar iCal feed)."""
import datetime, json, os, re, urllib.request

FEED = "https://www.brooklynbp.nyc.gov/events/list/?ical=1"
OUT = "data/civic-calendar/bp-office.json"

def unfold(text):
    return re.sub(r"\r?\n[ \t]", "", text)

def val(block, key):
    m = re.search(r"^" + key + r"(?:;[^:\n]*)?:(.*)$", block, re.M)
    return m.group(1).strip().replace("\\,", ",").replace("\\;", ";").replace("\\n", " ") if m else ""

def main():
    req = urllib.request.Request(FEED, headers={"User-Agent": "Mozilla/5.0 (bkcb6.app calendar)"})
    try:
        raw = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
    except Exception as e:
        print("feed unreachable:", e)
        if os.path.exists(OUT):
            return
        raw = ""
    events = []
    for b in re.findall(r"BEGIN:VEVENT(.*?)END:VEVENT", unfold(raw), re.S):
        start = val(b, "DTSTART")
        m = re.match(r"(\d{4})(\d{2})(\d{2})(?:T(\d{2})(\d{2}))?", start)
        if not m:
            continue
        d = "%s-%s-%s" % m.group(1, 2, 3)
        t = ""
        if m.group(4):
            h, mi = int(m.group(4)), int(m.group(5))
            t = "%d:%02d %s" % ((h % 12) or 12, mi, "AM" if h < 12 else "PM")
        events.append({"d": d, "t": t, "l": val(b, "SUMMARY"), "loc": val(b, "LOCATION"), "u": val(b, "URL")})
    events.sort(key=lambda e: (e["d"], e["t"]))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump({"generated": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "source": "https://www.brooklynbp.nyc.gov/events/",
               "events": events}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("bp office events:", len(events))

if __name__ == "__main__":
    main()
