"""Uppdaterar tv.json: världscupen i längd och skidskytte tre veckor framåt.

Körs av GitHub Actions en gång i veckan (.github/workflows/tv.yml).
Källor:
- Längd: FIS officiella kalenderflöde (iCal) för världscupen, och FIS tävlingssidor
  för tävlingsnumret (codex) som behövs för länken till liveresultaten.
  Sänds på Viaplay, utom tävlingar i Sverige som SVT sänder.
- Skidskytte: SVT:s guide med sändningstider för säsongen (SVT_URLS nedan).
Går en källa inte att läsa behålls det som redan fanns för den sporten.
Inga nycklar eller inloggningar används.
"""
import json, os, re, sys, time, urllib.request
from datetime import datetime, timedelta, date
from zoneinfo import ZoneInfo

SE = ZoneInfo("Europe/Stockholm")
DAYS = int(os.environ.get("TV_DAYS", "21"))
SEASON = os.environ.get("FIS_SEASON", "")  # t.ex. 2027 för säsongen 2026/27; tomt = räknas ut
SVT_URLS = [u for u in os.environ.get("SVT_URLS", "https://www.svt.se/sport/skidskytte/varldscupen-i-skidskytte-20262027").split() if u]
UA = {"User-Agent": "sjusjokartan-tv/1.0 (privat familjekarta; uppdateras en gang i veckan)"}
OUT = "tv.json"
DRY = os.environ.get("TV_DRY") == "1"

def get(url, tries=3):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as e:
            print("  försök", i + 1, url, e)
            time.sleep(4 * (i + 1))
    raise RuntimeError("kunde inte hämta " + url)

now = datetime.now(SE)
today = now.date()
first, last = today - timedelta(days=1), today + timedelta(days=DAYS)
if not SEASON:
    SEASON = str(today.year + 1 if today.month >= 7 else today.year)

# ---------------- längd: FIS ----------------
SV = [(r"Heat Mass Start", "heatmasstart"), (r"Mass Start", "masstart"), (r"Interval Start", "intervallstart"),
      (r"Team Sprint Qualification", "teamsprint, kval"), (r"Team Sprint Final", "teamsprint, final"), (r"Team Sprint", "teamsprint"),
      (r"Sprint Qualification", "sprint, kval"), (r"Sprint Final", "sprint, final"), (r"Sprint", "sprint"),
      (r"Skiathlon", "skiathlon"), (r"Pursuit", "jaktstart"), (r"Mixed Relay", "mixstafett"), (r"Relay", "stafett"),
      (r"Classic", "klassiskt"), (r"Free", "fristil")]

def sv_event(ev, gender):
    s = ev
    m = re.match(r"\s*([\d.,x]+)\s*km\s*", s)
    dist = ""
    if m:
        dist = m.group(1).replace(".", ",") + " km"; s = s[m.end():]
    parts = []
    for pat, rep in SV:
        if re.search(pat, s):
            parts.append(rep); s = re.sub(pat, "", s)
    style = [p for p in parts if p in ("klassiskt", "fristil")]
    kind = [p for p in parts if p not in ("klassiskt", "fristil")]
    name = ", ".join(kind) if kind else ev.strip()
    name = name[:1].upper() + name[1:]
    if dist and not name.lower().startswith("sprint") and "teamsprint" not in name.lower():
        name = name + " " + dist
    if style:
        name += " " + style[0]
    g = {"Men": "herrar", "Women": "damer", "Mixed": "mix"}.get(gender, "")
    return name + (", " + g if g else "")

def ics_events(text):
    text = re.sub(r"\r?\n[ \t]", "", text)  # vikta rader
    for blk in re.findall(r"BEGIN:VEVENT(.*?)END:VEVENT", text, re.S):
        f = {}
        for line in blk.strip().splitlines():
            if ":" in line:
                k, v = line.split(":", 1); f[k.split(";")[0]] = v
        yield f

def fis():
    ics = get("https://www.fis-ski.com/DB/services/public/icalendar-feed-fis-events.html?seasoncode=%s&sectorcode=CC&categorycode=WC" % SEASON)
    out = []
    for f in ics_events(ics):
        dt = f.get("DTSTART", "")
        m = re.match(r"(\d{8})T(\d{6})Z", dt)
        if not m:
            continue
        t = datetime.strptime(m.group(1) + m.group(2), "%Y%m%d%H%M%S").replace(tzinfo=ZoneInfo("UTC")).astimezone(SE)
        if not (first <= t.date() <= last):
            continue
        desc = f.get("DESCRIPTION", "").replace("\\n", "\n").replace("\\,", ",")
        if "World Cup" not in desc and "WC" not in f.get("CATEGORIES", ""):
            continue
        ev = re.search(r"Event:\s*([^\n\\]+)", desc); gd = re.search(r"Gender:\s*(\w+)", desc)
        rid = re.search(r"raceid=(\d+)", desc) or re.search(r"(\d+)$", f.get("UID", ""))
        summ = f.get("SUMMARY", "")
        place = re.match(r"\s*([^()\-]+?)\s*\((\w{3})\)", summ)
        p, nat = (place.group(1), place.group(2)) if place else (f.get("LOCATION", "").strip(), "")
        e = {"d": t.date().isoformat(), "t": t.strftime("%H.%M"), "s": "langd",
             "n": sv_event(ev.group(1) if ev else summ, gd.group(1) if gd else ""), "p": p,
             "ch": "SVT" if nat == "SWE" else "Viaplay"}
        if rid:
            e["rid"] = rid.group(1)
        out.append(e)
    return out

def fis_codex(entries):
    """raceid -> codex, från FIS tävlingssidor för de tävlingshelger som ligger i fönstret."""
    want = {e["rid"] for e in entries if e.get("rid")}
    if not want:
        return {}
    cal = get("https://www.fis-ski.com/DB/cross-country/calendar-results.html?sectorcode=CC&seasoncode=%s&categorycode=WC" % SEASON)
    evids = []
    for m in re.finditer(r'id="(\d{5,})"[^>]*>(.*?)(?=<div class="table-row|\Z)', cal, re.S):
        dr = re.search(r">\s*(\d{1,2})(?:\s*\w{3})?\s*-\s*(\d{1,2})\s+(\w{3})\s+(\d{4})\s*<", m.group(2)) or re.search(r">\s*(\d{1,2})()\s+(\w{3})\s+(\d{4})\s*<", m.group(2))
        if not dr:
            continue
        try:
            end = datetime.strptime("%s %s %s" % (dr.group(2) or dr.group(1), dr.group(3), dr.group(4)), "%d %b %Y").date()
        except ValueError:
            continue
        if first - timedelta(days=4) <= end <= last + timedelta(days=4):
            evids.append(m.group(1))
    codex = {}
    for ev in dict.fromkeys(evids):
        try:
            html = get("https://www.fis-ski.com/DB/general/event-details.html?sectorcode=CC&eventid=%s&seasoncode=%s" % (ev, SEASON))
        except Exception as e:
            print("  hoppar över tävlingshelg", ev, e); continue
        for row in re.split(r'<div class="table-row', html):
            r = re.search(r"raceid=(\d+)", row)
            if not r or r.group(1) not in want:
                continue
            c = re.search(r"live\.fis-ski\.com/cc-(\d{3,5})", row) or re.search(r'link__text[^>]*>\s*(\d{4})\s*<', row) \
                or re.search(r'justify-center"\s+href="[^"]*raceid=\d+"[^>]*>\s*(\d{4})\s*<', row)
            if c:
                codex[r.group(1)] = c.group(1).zfill(4)
        time.sleep(1)
    return codex

# ---------------- skidskytte: SVT ----------------
MAN = {m: i + 1 for i, m in enumerate(["januari", "februari", "mars", "april", "maj", "juni", "juli", "augusti", "september", "oktober", "november", "december"])}

def sv_bt(what):
    w = what.strip().rstrip(".").strip()
    g = re.search(r"\(\s*([dh])\s*\)", w)
    w = re.sub(r"\s*\(\s*[dh]\s*\)", "", w).strip()
    w = {"singlemixed stafett": "singelmixstafett", "mixed stafett": "mixstafett"}.get(w.lower(), w)
    w = w[:1].upper() + w[1:]
    return w + (", " + ("damer" if g.group(1) == "d" else "herrar") if g else "")

def svt():
    out = []
    for url in SVT_URLS:
        html = get(url)
        txt = re.sub(r"<[^>]+>", "\n", html)
        txt = re.sub(r"&nbsp;|\xa0", " ", txt)
        day = None
        for line in (l.strip() for l in txt.splitlines()):
            m = re.match(r"^(\d{1,2})\s+(%s)\s*:?\s*$" % "|".join(MAN), line, re.I)
            if m:
                mo = MAN[m.group(2).lower()]
                y = int(SEASON) - 1 if mo >= 7 else int(SEASON)
                day = date(y, mo, int(m.group(1))); continue
            m = re.match(r"^(\d{1,2}[.:]\d{2})\s*[-–]\s*(\d{1,2}[.:]\d{2})\s*,\s*([^,]+),\s*världscupen\s*,\s*([^,]+),\s*(.+)$", line, re.I)
            if m and day and first <= day <= last:
                out.append({"d": day.isoformat(), "t": m.group(1).replace(":", "."), "end": m.group(2).replace(":", "."), "s": "skidskytte",
                            "n": sv_bt(m.group(5)), "p": m.group(4).strip().replace("Nove Mesto", "Nové Město"), "ch": m.group(3).strip().replace("/", " / ")})
    # same programme listed twice (as on the page for one day) -> keep one
    seen, uniq = set(), []
    for e in out:
        k = (e["d"], e["t"], e["n"], e["ch"])
        if k not in seen:
            seen.add(k); uniq.append(e)
    return uniq

# ---------------- ihop ----------------
old = {}
try:
    old = json.load(open(OUT, encoding="utf-8"))
except Exception:
    pass
keep_old = lambda s: [e for e in old.get("e", []) if e.get("s") == s and first.isoformat() <= (e.get("d2") or e["d"]) and e["d"] <= last.isoformat()]
errors = []
try:
    L = fis(); print("längd:", len(L), "lopp")
    try:
        cx = fis_codex(L); print("codex för", len(cx), "lopp")
    except Exception as e:
        cx = {}; errors.append("codex: %s" % e)
    for e in L:
        rid = e.pop("rid", None)
        if rid and rid in cx:
            e["live"] = "https://live.fis-ski.com/cc-%s/results-pda.htm" % cx[rid]
        elif rid:
            e["res"] = "https://www.fis-ski.com/DB/general/results.html?sectorcode=CC&raceid=%s" % rid
    if not L:
        errors.append("FIS gav inga lopp i fönstret")
except Exception as e:
    errors.append("FIS: %s" % e); L = keep_old("langd")
try:
    B = svt(); print("skidskytte:", len(B), "sändningar")
    if not B:
        errors.append("SVT gav inga sändningar i fönstret"); B = keep_old("skidskytte")
except Exception as e:
    errors.append("SVT: %s" % e); B = keep_old("skidskytte")

E = sorted(L + B, key=lambda e: (e["d"], e.get("t") or "", e["s"]))
res = {"v": 2, "updated": today.isoformat(), "auto": True, "from": first.isoformat(), "to": last.isoformat(),
       "note": "Längd: starttider från FIS (svensk tid), sänds på Viaplay. Skidskytte: SVT:s sändningstider. Uppdateras automatiskt varje vecka.",
       "links": [["SVT skidskytte", SVT_URLS[0]] if SVT_URLS else None, ["FIS liveresultat", "https://www.fis-ski.com/DB/cross-country/live.html"], ["Viaplay", "https://viaplay.se/"]],
       "e": E}
res["links"] = [l for l in res["links"] if l]
if errors:
    res["warn"] = errors
print(json.dumps(res, ensure_ascii=False, indent=1)[:6000])
for e in errors:
    print("VARNING:", e)
if not DRY:
    if not E and old.get("e"):
        print("Inget nytt alls, behåller den gamla filen."); sys.exit(0)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=0)
