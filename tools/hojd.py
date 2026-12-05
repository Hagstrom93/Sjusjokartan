"""Hämtar höjd över havet för punkter längs spårnätet från Kartverkets öppna höjd-API
(ws.geonorge.no/hoydedata, CC BY 4.0) och sparar dem i hojd.json, som kartan använder för
höjdprofiler, tidsberäkning och rundgeneratorn. Körs för hand under Actions.

Fortsätter där förra körningen slutade: punkter som redan finns i hojd.json hoppas över, och det som
hunnits hämtas sparas även om tiden tar slut. Kör igen tills loggen säger att allt är klart.

tools/hojd_punkter.json: {cell, p:[[gx,gy,lat,lng],...]}  (gx,gy = ruta i kartans enheter / cell)
hojd.json:              {v, cell, src, n, k:[gx,gy,z_dm, ...]}  (z i decimeter)"""
import json,time,os,urllib.request,urllib.parse,concurrent.futures as cf
UA={"User-Agent":"Sjusjokartan (github.com/Hagstrom93/sjusjokartan) hojddata-batch","Accept":"application/json"}
API="https://ws.geonorge.no/hoydedata/v1/punkt"
BUDGET=float(os.environ.get("BUDGET_MIN","45"))*60
src=json.load(open("tools/hojd_punkter.json"));P=src["p"];C=src["cell"]
have={}
if os.path.exists("hojd.json"):
    try:
        d=json.load(open("hojd.json"))
        if d.get("cell")==C:
            k=d["k"];have={(k[i],k[i+1]):k[i+2] for i in range(0,len(k),3)}
    except Exception as e:print("kunde inte läsa gammal hojd.json",e)
todo=[p for p in P if (p[0],p[1]) not in have]
print("har",len(have),"kvar",len(todo),flush=True)
def ask(chunk):
    pts=json.dumps([[p[3],p[2]] for p in chunk],separators=(",",":"))
    q=urllib.parse.urlencode({"koordsys":4258,"punkter":pts,"geojson":"false"})
    for t in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(API+"?"+q,headers=UA),timeout=20) as f:j=json.load(f)
            return [(p[0],p[1],int(round(float(r["z"])*10))) for p,r in zip(chunk,j.get("punkter") or []) if r.get("z") is not None]
        except Exception as e:
            time.sleep(2+3*t)
    return None
def save():
    k=[];
    for (gx,gy),z in sorted(have.items(),key=lambda x:(x[0][1],x[0][0])):k+=[gx,gy,z]
    json.dump({"v":1,"cell":C,"src":"Kartverket høydedata (CC BY 4.0)","n":len(have),"k":k},open("hojd.json","w"),separators=(",",":"))
t0=time.time();chunks=[todo[i:i+50] for i in range(0,len(todo),50)];done=0;failed=0
with cf.ThreadPoolExecutor(max_workers=3) as ex:
    futs={}
    it=iter(chunks)
    def submit():
        c=next(it,None)
        if c is not None and time.time()-t0<BUDGET:futs[ex.submit(ask,c)]=c
    for _ in range(6):submit()
    while futs:
        f=next(cf.as_completed(futs));c=futs.pop(f);r=f.result()
        if r is None:failed+=1
        else:
            for gx,gy,z in r:have[(gx,gy)]=z
        done+=1
        if done%40==0:print(len(have),"av",len(P),"punkter",flush=True);save()
        submit()
save()
print("klart" if len(have)>=len(P)*0.995 else "delvis klart, kör igen för resten",len(have),"av",len(P),"misslyckade bitar",failed,flush=True)
