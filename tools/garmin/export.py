"""Bygger Garmin-kartan (privat/garmin/Sjusjokartan.img) av kartans spår och platser.

Körs av GitHub Actions (.github/workflows/garmin.yml) när platser eller spår ändras.
1. Öppnar kartan i en webbläsare utan skärm och hämtar spårnätet och platserna i lat/lon.
2. Skriver dem som OpenStreetMap-data (sjusjo.osm) med egna taggar.
3. mkgmap (gratis, öppen källkod) gör om det till en genomskinlig Garmin-karta som läggs ovanpå klockans egen karta.
"""
import asyncio, json, subprocess, sys, os, time, xml.sax.saxutils as sx
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "build-garmin")

async def grab():
    srv = subprocess.Popen([sys.executable, "-m", "http.server", "8765", "-d", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.5)
    try:
        async with async_playwright() as p:
            exe = "/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else None
            b = await p.chromium.launch(executable_path=exe, args=["--no-sandbox"])
            ctx = await b.new_context()
            async def only_local(route):
                if route.request.url.startswith("http://localhost:8765"): await route.continue_()
                else: await route.abort()
            await ctx.route("**/*", only_local)
            pa = await ctx.new_page()
            await pa.goto("http://localhost:8765/index.html?test", wait_until="load")
            await pa.wait_for_function("window.__karta&&__karta.garmin&&__karta.garmin()", timeout=60000)
            d = await pa.evaluate("__karta.garmin()")
            await b.close()
            return d
    finally:
        srv.terminate()

PIN = {  # our category -> (tag value, label prefix)
    "hytta": ("hytta", ""), "fika": ("fika", ""), "selfie": ("selfie", ""), "varning": ("varning", "Varning: "),
    "vagpass": ("vagpass", ""), "vagbom": ("vagbom", ""), "koll": ("koll", ""), "namn": ("namn", ""),
    "ort": ("ort", ""), "parkering": ("parkering", ""), "ovrigt": ("ovrigt", ""),
}

def label(p):
    n = (p.get("name") or "").strip()
    c = p["cat"]
    if c == "vagpass" and n.lower() in ("", "vägpassage"): n = "Vägpassage - ta av skidorna"
    if c == "selfie" and n.lower().startswith("dags för selfie"): n = "Selfie"
    pre = PIN.get(c, ("", ""))[1]
    if pre and not n.lower().startswith(pre.strip(": ").lower()): n = pre + n
    return n[:60]

def write_osm(d, path):
    nid, wid = [0], [0]
    nodes, ways = [], []
    def node(lat, lon, tags=None):
        nid[0] -= 1
        t = "".join('<tag k="%s" v=%s/>' % (k, sx.quoteattr(v)) for k, v in (tags or {}).items())
        nodes.append('<node id="%d" lat="%.6f" lon="%.6f" version="1">%s</node>' % (nid[0], lat, lon, t))
        return nid[0]
    def way(pts, tags):
        if len(pts) < 2: return
        refs = [node(a, b) for a, b in pts]
        wid[0] -= 1
        t = "".join('<tag k="%s" v=%s/>' % (k, sx.quoteattr(v)) for k, v in tags.items())
        ways.append('<way id="%d" version="1">%s%s</way>' % (wid[0], "".join('<nd ref="%d"/>' % r for r in refs), t))
    lats, lons = [], []
    for e in d["edges"]:
        tags = {"sj": "trail_rare" if e["rare"] else "trail"}
        if e["name"]: tags["name"] = e["name"]
        way(e["p"], tags)
        for a, b in e["p"]: lats.append(a); lons.append(b)
    for l in d["lines"]:
        for part in l["p"]: way(part, {"sj": "birken", "name": l["name"]})
    for p in d["pins"]:
        v = PIN.get(p["cat"])
        if not v: continue
        node(p["ll"][0], p["ll"][1], {"sj": v[0], "name": label(p)})
    m = 0.01
    with open(path, "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<osm version="0.6" generator="sjusjokartan">\n')
        f.write('<bounds minlat="%.5f" minlon="%.5f" maxlat="%.5f" maxlon="%.5f"/>\n' % (min(lats) - m, min(lons) - m, max(lats) + m, max(lons) + m))
        f.write("\n".join(nodes) + "\n" + "\n".join(ways) + "\n</osm>\n")
    print("osm:", len(d["edges"]), "spårbitar,", sum(len(l["p"]) for l in d["lines"]), "Birken-bitar,", len(d["pins"]), "platser")

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    d = asyncio.run(grab())
    if not d or not d.get("edges"): sys.exit("Fick inget spårnät från kartan")
    write_osm(d, os.path.join(OUT, "sjusjo.osm"))
