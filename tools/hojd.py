"""Hämtar höjd över havet för punkter längs spårnätet från Kartverkets öppna höjd-API
(ws.geonorge.no/hoydedata, CC BY 4.0) och sparar dem i hojd.json, som kartan använder för
höjdprofiler, tidsberäkning och rundgeneratorn. Körs för hand under Actions när spåren har ändrats.

tools/hojd_punkter.json: {cell, p:[[gx,gy,lat,lng],...]}  (gx,gy = ruta i kartans enheter / cell)
hojd.json:              {v, cell, src, k:[gx,gy,z_dm, ...]}  (z i decimeter)"""
import json,time,urllib.request,urllib.parse,sys
UA={"User-Agent":"Sjusjokartan (github.com/Hagstrom93/sjusjokartan) hojddata-batch","Accept":"application/json"}
API="https://ws.geonorge.no/hoydedata/v1/punkt"
src=json.load(open("tools/hojd_punkter.json"));P=src["p"]
def ask(chunk):
    pts=json.dumps([[p[3],p[2]] for p in chunk],separators=(",",":"))
    q=urllib.parse.urlencode({"koordsys":4258,"punkter":pts,"geojson":"false"})
    with urllib.request.urlopen(urllib.request.Request(API+"?"+q,headers=UA),timeout=60) as f:return json.load(f)
out=[];n=50;i=0;fails=0;shown=False
while i<len(P):
    chunk=P[i:i+n]
    try:j=ask(chunk)
    except urllib.error.HTTPError as e:
        body=e.read()[:300];print("HTTP",e.code,body,flush=True)
        if e.code in (400,413,414) and n>10:n=max(10,n//2);continue
        fails+=1;time.sleep(5*fails)
        if fails>8:sys.exit("for manga fel")
        continue
    except Exception as e:
        print("fel",e,flush=True);fails+=1;time.sleep(5*fails)
        if fails>8:sys.exit("for manga fel")
        continue
    if not shown:print("exempel:",json.dumps(j)[:400],flush=True);shown=True
    pk=j.get("punkter") or []
    for p,r in zip(chunk,pk):
        z=r.get("z")
        if z is not None:out+= [p[0],p[1],int(round(float(z)*10))]
    i+=len(chunk);fails=0
    if (i//n)%40==0:print(i,"av",len(P),flush=True)
    time.sleep(0.25)
json.dump({"v":1,"cell":src["cell"],"src":"Kartverket høydedata (CC BY 4.0)","n":len(out)//3,"k":out},open("hojd.json","w"),separators=(",",":"))
print("klart",len(out)//3,"punkter med höjd av",len(P))
