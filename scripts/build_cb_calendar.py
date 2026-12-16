#!/usr/bin/env python3
"""
Build a calendar for every community board in the city, one file per borough:
data/civic-calendar/{manhattan,bronx,brooklyn,queens,staten-island}-cbs.json
(59 boards in all; brooklyn-cbs.json keeps the layout it always had).

Two sources, in priority order.

  feed      Some boards publish a real calendar feed (see probe.json). Those
            events are confirmed listings and carry everything the board
            actually posted.

  standing  Every board's standing full-board meeting rule is published in the
            city's own community board dataset as structured text, e.g.
            "Second Tuesday, 6:30pm". That generates a monthly meeting date for
            the boards with no feed at all.

Standing entries are the published rule, not a confirmed listing: boards move
meetings for holidays and most take a summer recess. Every generated event is
tagged source="standing" and carries the rule it came from, so the page can
label it as the standing schedule. A standing entry is suppressed in any month
where that board's own feed already supplies a meeting, so a real listing always
wins over a generated one.

Usage:  python3 scripts/build_cb_calendar.py              every borough
        python3 scripts/build_cb_calendar.py Manhattan Queens   only those
"""

import json
import os
import re
import sys
from datetime import date, datetime, timedelta, timezone

import requests

OUT_DIR = "data/civic-calendar"
PROBE = os.path.join(OUT_DIR, "probe.json")
BOARDS_SRC = ("https://data.cityofnewyork.us/resource/ruf7-3wgc.json"
              "?$limit=100")
BOROUGHS = ["Manhattan", "Bronx", "Brooklyn", "Queens", "Staten Island"]


GUIDE = "data/guide/what-it-does-2026-11-30.md"

# A board whose own site shows its meetings from a public Google Calendar. The probe looks for a feed on the board's
# site and cannot find these, so they are named here. Manhattan 7's is the calendar on mcb7.org ("MCB7 Public Calendar").
EXTRA_FEEDS = {
    ("Manhattan", 7): ("https://calendar.google.com/calendar/ical/"
                       "2423cfeea1b6a6edeb8dcb3c1b25e7563b8371b026f0707ff433621c1765198e%40group.calendar.google.com"
                       "/public/basic.ics"),
}
FULL_BOARD = re.compile(r"\b(full board|general board|monthly board)\b", re.I)


def guide_rules():
    """{(borough, cb): "First Tuesday, 6:30 PM"} from the Community boards table of the
    guide, where each board's Full Board schedule was checked against the board's own
    published schedule. The city dataset is older in places; where the two differ,
    the guide is the one used."""
    out = {}
    if not os.path.exists(GUIDE):
        return out
    for line in open(GUIDE, encoding="utf-8"):
        m = re.match(r"\|\s*(Bronx|Brooklyn|Manhattan|Queens|Staten Island) (\d+)\s*\|[^|]*\|\s*([^|]+?)\s*\|", line)
        if m:
            out[(m.group(1), int(m.group(2)))] = m.group(3)
    return out


def pick_rule(city_text, guide_text):
    """The standing rule to generate dates from, and the text to show for it."""
    city = parse_rule(city_text)
    if not guide_text:
        return city
    guide = parse_rule(guide_text)
    if not guide:
        return None            # the guide says there is no fixed date ("Date varies with location")
    if city and (city["ordinal"], city["weekday"]) == (guide["ordinal"], guide["weekday"]):
        # same day of the month: keep the dataset's month-by-month exceptions, take the guide's hour
        city = dict(city)
        if guide["time"]:
            city["time"] = guide["time"]
        city["text"] = guide_text.strip()
        return city
    return guide


def _sites():
    """a board's website from the site's own boards file, for a board the city dataset lists without one"""
    try:
        return {str(b["borocd"]): b.get("website") for b in json.load(open("app/data/civic/boards.json", encoding="utf-8"))}
    except (OSError, ValueError):
        return {}


SITES = _sites()


def out_path(borough):
    return os.path.join(OUT_DIR, borough.lower().replace(" ", "-") + "-cbs.json")
UA = {"User-Agent": "bkcb6.app civic calendar (mracioppo@cb.nyc.gov)"}
TIMEOUT = 25
MONTHS_AHEAD = 12
KEEP_DAYS = 7       # how long a board keeps its last good feed read while its site cannot be reached

WEEKDAYS = {"monday": 0, "tuesday": 1, "wednesday": 2, "thursday": 3,
            "friday": 4, "saturday": 5, "sunday": 6}
ORDINALS = {"first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5,
            "1st": 1, "2nd": 2, "3rd": 3, "4th": 4, "5th": 5}
MONTH_NAMES = {"january": 1, "february": 2, "march": 3, "april": 4, "may": 5,
               "june": 6, "july": 7, "august": 8, "september": 9,
               "october": 10, "november": 11, "december": 12}


# --------------------------------------------------------------------------
# standing meeting rules
# --------------------------------------------------------------------------

def parse_time(text):
    m = re.search(r"(\d{1,2})(?::(\d{2}))?\s*([ap])\.?m\.?", text, re.I)
    if not m:
        return None
    hour, minute, ampm = int(m.group(1)), m.group(2) or "00", m.group(3).lower()
    return "%d:%s %s" % (hour, minute, "AM" if ampm == "a" else "PM")


def parse_rule(text):
    """'Third Monday (fourth Monday in January and February), 7:00pm'

    Returns {"ordinal": 3, "weekday": 0, "time": "7:00 PM",
             "exceptions": {1: 4, 2: 4}} where exceptions map month -> ordinal.
    """
    if not text:
        return None
    lowered = text.lower()

    exceptions = {}
    for inner in re.findall(r"\(([^)]*)\)", lowered):
        ord_m = re.search(r"\b(first|second|third|fourth|fifth|last|1st|2nd|3rd|4th|5th)\b", inner)
        if not ord_m:
            continue
        alt = 99 if ord_m.group(1) == "last" else ORDINALS[ord_m.group(1)]
        for name, num in MONTH_NAMES.items():
            if name in inner:
                exceptions[num] = alt

    main = re.sub(r"\([^)]*\)", " ", lowered)
    # "Second to last Thursday": the one before the last
    main = re.sub(r"\bsecond[\s-]+to[\s-]+last\b", "penultimate", main)
    ord_m = re.search(r"\b(penultimate|first|second|third|fourth|fifth|last|1st|2nd|3rd|4th|5th)\b", main)
    day_m = re.search(r"\b(monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b", main)
    if not ord_m or not day_m:
        return None
    ordinal = {"last": 99, "penultimate": 98}.get(ord_m.group(1)) or ORDINALS[ord_m.group(1)]
    return {
        "ordinal": ordinal,
        "weekday": WEEKDAYS[day_m.group(1)],
        "time": parse_time(text),
        "exceptions": exceptions,
        "text": text.strip(),
    }


def nth_weekday(year, month, weekday, ordinal):
    """ordinal 99 means the last such weekday in the month, 98 the one before it."""
    first = date(year, month, 1)
    offset = (weekday - first.weekday()) % 7
    days = []
    d = first + timedelta(days=offset)
    while d.month == month:
        days.append(d)
        d += timedelta(days=7)
    if not days:
        return None
    if ordinal == 99:
        return days[-1]
    if ordinal == 98:
        return days[-2] if len(days) > 1 else None
    if ordinal <= len(days):
        return days[ordinal - 1]
    return None


def standing_dates(rule, start, months):
    out = []
    year, month = start.year, start.month
    for _ in range(months):
        ordinal = rule["exceptions"].get(month, rule["ordinal"])
        d = nth_weekday(year, month, rule["weekday"], ordinal)
        if d and d >= start:
            out.append(d)
        month += 1
        if month > 12:
            month, year = 1, year + 1
    return out


# --------------------------------------------------------------------------
# feeds
# --------------------------------------------------------------------------

def unfold(text):
    out = []
    for line in text.replace("\r\n", "\n").split("\n"):
        if line[:1] in (" ", "\t") and out:
            out[-1] += line[1:]
        else:
            out.append(line)
    return out


def unescape(value):
    return (value.replace("\\n", " ").replace("\\,", ",")
                 .replace("\\;", ";").replace("\\\\", "\\").strip())


def parse_ics(text):
    """Minimal VEVENT reader: enough for date, time, title, place, link."""
    events, cur = [], None
    for line in unfold(text):
        if line.startswith("BEGIN:VEVENT"):
            cur = {}
            continue
        if line.startswith("END:VEVENT"):
            if cur:
                events.append(cur)
            cur = None
            continue
        if cur is None or ":" not in line:
            continue
        name, value = line.split(":", 1)
        key = name.split(";")[0].upper()
        if key == "DTSTART":
            cur["dtstart"] = value.strip()
            cur["allday"] = "VALUE=DATE" in name.upper()
        elif key in ("SUMMARY", "LOCATION", "URL"):
            cur[key.lower()] = unescape(value)
    return events


def ics_datetime(raw):
    raw = raw.strip()
    m = re.match(r"(\d{4})(\d{2})(\d{2})(?:T(\d{2})(\d{2}))?", raw)
    if not m:
        return None, None
    d = date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    if not m.group(4):
        return d, None
    hour, minute = int(m.group(4)), m.group(5)
    ampm = "AM" if hour < 12 else "PM"
    h12 = hour % 12 or 12
    return d, "%d:%s %s" % (h12, minute, ampm)


def parse_ics_full(text):
    """Every VEVENT with what a repeating meeting needs: UID, RRULE, EXDATE, RECURRENCE-ID, STATUS, each date's zone."""
    events, cur = [], None
    for line in unfold(text):
        if line.startswith("BEGIN:VEVENT"):
            cur = {"exdate": []}
            continue
        if line.startswith("END:VEVENT"):
            if cur:
                events.append(cur)
            cur = None
            continue
        if cur is None or ":" not in line:
            continue
        name, value = line.split(":", 1)
        parts = name.split(";")
        key = parts[0].upper()
        tzid = next((x.split("=", 1)[1] for x in parts[1:] if x.upper().startswith("TZID=")), None)
        if key in ("DTSTART", "RECURRENCE-ID"):
            cur[key.lower()] = (value.strip(), tzid)
        elif key == "EXDATE":
            cur["exdate"] += [(v.strip(), tzid) for v in value.split(",") if v.strip()]
        elif key in ("UID", "RRULE", "STATUS"):
            cur[key.lower()] = value.strip()
        elif key in ("SUMMARY", "LOCATION", "URL"):
            cur[key.lower()] = unescape(value)
    return events


def local_start(raw, tzid, zone):
    """(New York date-time, all day?) for an iCalendar date or date-time, whatever zone it was written in."""
    from zoneinfo import ZoneInfo
    m = re.match(r"(\d{4})(\d{2})(\d{2})(?:T(\d{2})(\d{2})(\d{2})?(Z)?)?$", raw)
    if not m:
        return None, False
    y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
    if m.group(4) is None:
        return datetime(y, mo, d, tzinfo=zone), True
    if m.group(7):
        src = timezone.utc
    else:
        try:
            src = ZoneInfo(tzid) if tzid else zone
        except Exception:
            src = zone
    return datetime(y, mo, d, int(m.group(4)), int(m.group(5)), tzinfo=src).astimezone(zone), False


def expand_recurring(text, start, end):
    """A Google Calendar feed as one row per meeting from start up to end (dates), in New York time.

    Google lists a repeating meeting once, with a rule. Each date that was edited or moved is a second entry that
    stands in for that one date, and a date taken off the series is listed as an exception. Reading only each
    entry's own start date misses every meeting that comes from a rule and keeps a date that has been moved, so
    the rule is carried out here. Rows come back in the shape parse_ics gives.
    """
    from zoneinfo import ZoneInfo
    from dateutil.rrule import rrulestr
    zone = ZoneInfo("America/New_York")
    lo = datetime(start.year, start.month, start.day)
    hi = datetime(end.year, end.month, end.day)
    evs = parse_ics_full(text)
    moved = set()       # (uid, original start) for every date that has an entry of its own
    for e in evs:
        if e.get("recurrence-id") and e.get("uid"):
            rid, _ = local_start(e["recurrence-id"][0], e["recurrence-id"][1], zone)
            if rid:
                moved.add((e["uid"], rid.replace(tzinfo=None)))
    out = []

    def add(e, when, allday):
        if e.get("status", "").upper() == "CANCELLED" or not (lo <= when < hi):
            return
        row = {"dtstart": when.strftime("%Y%m%d") if allday else when.strftime("%Y%m%dT%H%M%S"), "allday": allday}
        if e.get("summary"):
            # "Parks Committee **New Date**" reads as "Parks Committee (new date)"
            row["summary"] = re.sub(r"\s*\*\*\s*(.+?)\s*\*\*", lambda m: " (%s)" % m.group(1).lower(), e["summary"]).strip()
        if e.get("location"):
            # the street address without the city, state, ZIP and country the calendar adds
            row["location"] = re.sub(r"(,\s*New York)?(,\s*NY)?(\s+\d{5}(-\d{4})?)?(,\s*(USA|United States))?$", "", e["location"]).strip()
        if e.get("url"):
            row["url"] = e["url"]
        out.append(row)

    for e in evs:
        if not e.get("dtstart"):
            continue
        first, allday = local_start(e["dtstart"][0], e["dtstart"][1], zone)
        if not first:
            continue
        first = first.replace(tzinfo=None)      # New York clock time: a 6:30 PM meeting stays at 6:30 PM across the clock change
        if e.get("rrule") and not e.get("recurrence-id"):
            rule = e["rrule"]
            m = re.search(r"UNTIL=(\d{8}T\d{6}Z?|\d{8})", rule)
            if m:
                until, day_only = local_start(m.group(1), None, zone)
                until = until.replace(tzinfo=None)
                rule = rule.replace(m.group(0), "UNTIL=" + (until.strftime("%Y%m%d") + "T235959" if day_only else until.strftime("%Y%m%dT%H%M%S")))
            skip = set()
            for raw, tz in e["exdate"]:
                x, _ = local_start(raw, tz, zone)
                if x:
                    skip.add(x.replace(tzinfo=None))
            for occ in rrulestr(rule, dtstart=first).between(lo, hi, inc=True):
                if occ in skip or (e.get("uid"), occ) in moved:
                    continue
                add(e, occ, allday)
        else:
            add(e, first, allday)
    out.sort(key=lambda r: r["dtstart"])
    return out


def fetch_feed(url, start=None, end=None):
    """The feed's rows, or None when it could not be read today (an empty feed is an empty list)."""
    try:
        r = requests.get(url, headers=UA, timeout=TIMEOUT)
        r.raise_for_status()
        if "calendar.google.com" in url:
            # all of it or none of it: if the rules cannot be carried out, the board is left without a feed for the day
            return expand_recurring(r.text, start, end)
        return parse_ics(r.text)
    except Exception as exc:
        print("  feed failed (%s): %s" % (type(exc).__name__, url))
        return None


# --------------------------------------------------------------------------

# (date, text in the title) of CB6 feed listings that are not meetings
REMOVED_CB6 = [("2026-12-15", "Human Services and Environmental Sustainability")]


def main():
    want = [b for b in BOROUGHS if b in sys.argv[1:]] or BOROUGHS
    r = requests.get(BOARDS_SRC, headers=UA, timeout=TIMEOUT)
    r.raise_for_status()
    rows = r.json()

    feeds = {}
    if os.path.exists(PROBE):
        probe = json.load(open(PROBE, encoding="utf-8"))
        # a probe written before every borough was covered lists Brooklyn only
        feeds = {(b.get("borough") or "Brooklyn", b["cb"]): b["feed"]
                 for b in probe["boards"] if b.get("feed")}
    else:
        print("note: probe.json absent, standing schedules only")
    for key, url in EXTRA_FEEDS.items():
        feeds.setdefault(key, url)

    today = datetime.now(timezone.utc).date()
    horizon = date(today.year + 1, today.month, 1)
    guide = guide_rules()
    total = 0
    for borough in want:
        boards = sorted((x for x in rows if x.get("borough") == borough),
                        key=lambda x: int(x["community_board_1"]))
        total += build_borough(borough, boards, feeds, today, horizon, guide)
    print("\nboards in all: %d" % total)
    return 0


def build_borough(borough, boards, feeds, today, horizon, guide):
    out, counts = {}, {"feed": 0, "standing": 0}

    # what this file held after the last run: a board whose site does not answer today keeps what was read then
    prev, prev_day = {}, ""
    try:
        was_file = json.load(open(out_path(borough), encoding="utf-8"))
        prev, prev_day = was_file.get("boards", {}), (was_file.get("generated") or "")[:10]
    except Exception:
        pass

    def fresh(was):
        """True while the board's last good read is no more than KEEP_DAYS old."""
        day = was.get("feed_read") or prev_day
        try:
            return bool(day) and (today - date.fromisoformat(day)).days <= KEEP_DAYS
        except ValueError:
            return False

    for row in boards:
        cb = int(row["community_board_1"][1:])
        guide_text = guide.get((borough, cb))
        rule = pick_rule(row.get("cb_board_meeting"), guide_text)
        site = (row.get("cb_website") or {}).get("url") or SITES.get(str(row["community_board_1"])) or None
        events = []

        feed_url = feeds.get((borough, cb))
        was = prev.get(str(cb)) or {}
        feed_read = None
        # A site that is slow or down for a morning is not a board without a calendar: the feed found before is
        # tried again, and if it still cannot be read the meetings last read from it stay, for up to KEEP_DAYS days.
        if not feed_url and was.get("feed") and fresh(was):
            feed_url = was["feed"]
        feed_months = set()
        if feed_url:
            rows = fetch_feed(feed_url, today, horizon)
            if rows is None:
                rows = []
                if was.get("feed") == feed_url and fresh(was):
                    kept = [e for e in was.get("events", []) if e.get("source") == "feed" and e.get("date", "") >= today.isoformat()]
                    events += kept
                    feed_read = was.get("feed_read") or prev_day
                    for e in kept:
                        if FULL_BOARD.search(e.get("label") or ""):
                            feed_months.add((int(e["date"][:4]), int(e["date"][5:7])))
                    print("  %s CB%d: feed not read today, kept %d meetings from the read of %s" % (borough, cb, len(kept), feed_read))
            else:
                feed_read = today.isoformat()
            for ev in rows:
                d, tm = ics_datetime(ev.get("dtstart", ""))
                if not d or d < today or d >= horizon:
                    continue
                # listed on the board's feed but not a meeting: left out
                if borough == "Brooklyn" and cb == 6 and (d.isoformat(), True) in [(x, y in (ev.get("summary") or "")) for x, y in REMOVED_CB6]:
                    continue
                obj = {
                    "date": d.isoformat(),
                    "label": ev.get("summary") or "Community Board %d meeting" % cb,
                    "source": "feed",
                }
                if tm and not ev.get("allday"):
                    obj["time"] = tm
                if ev.get("location"):
                    obj["location"] = ev["location"]
                if ev.get("url"):
                    obj["href"] = ev["url"]
                    obj["linkText"] = "Full details \u2197"
                events.append(obj)
                # only a Full Board listing stands in for that month's standing date:
                # a committee meeting on the feed does not mean the board itself has posted its meeting
                if FULL_BOARD.search(obj["label"]):
                    feed_months.add((d.year, d.month))
            counts["feed"] += len(events)

        if rule:
            for d in standing_dates(rule, today, MONTHS_AHEAD):
                if (d.year, d.month) in feed_months:
                    continue  # a real listing already covers that month
                obj = {
                    "date": d.isoformat(),
                    "label": "%s CB%d Full Board Meeting" % (borough, cb),
                    "source": "standing",
                    "rule": rule["text"],
                }
                if rule["time"]:
                    obj["time"] = rule["time"]
                if site:
                    obj["href"] = site
                    obj["linkText"] = "Board website \u2197"
                events.append(obj)
                counts["standing"] += 1
        else:
            print("  %s CB%d: no fixed standing date (%r)"
                  % (borough, cb, guide_text or row.get("cb_board_meeting")))

        events.sort(key=lambda e: (e["date"], e.get("time") or "zz"))
        out[str(cb)] = {
            "cb": cb,
            "borough": borough,
            "site": site,
            "feed": feed_url,
            "feed_read": feed_read,
            "standing_rule": rule["text"] if rule else (guide_text or None),
            "events": events,
        }
        print("%-13s CB%-2d %-8s %2d events (%s)"
              % (borough, cb, "feed" if feed_url else "standing", len(events),
                 rule["text"] if rule else "no rule"))

    os.makedirs(OUT_DIR, exist_ok=True)
    payload = {
        "generated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "borough": borough,
        "horizon_months": MONTHS_AHEAD,
        "sources": {
            "feed": "the board's own published calendar",
            "standing": "the board's standing meeting rule: the board's own published schedule as checked for the site's guide, otherwise NYC Open Data ruf7-3wgc",
        },
        "boards": out,
    }
    with open(out_path(borough), "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=1, ensure_ascii=False)

    print("%s: %d boards | feed events: %d | standing events: %d | wrote %s"
          % (borough, len(out), counts["feed"], counts["standing"], out_path(borough)))
    return len(out)


if __name__ == "__main__":
    sys.exit(main())
