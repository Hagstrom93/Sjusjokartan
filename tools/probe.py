import urllib.request,re
UA={"User-Agent":"sjusjokartan/1.0"}
def get(u,b=False):
    r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60);d=r.read();return (d,r.headers.get("Content-Type")) if b else d.decode("utf-8","replace")
for svc in ["wms.hoyde-dtm-nhm-topobathy-25833","wms.hoyde-dtm-nhm-25833","wms.hoyde-dtm-nhm-25832","wms.fjellskygge","wms.terrengmodell"]:
    u="https://wms.geonorge.no/skwms1/"+svc+"?request=GetCapabilities&service=WMS"
    try:s=get(u)
    except Exception as e:print(svc,"FEL",e);continue
    names=re.findall(r"<Name>([^<]+)</Name>",s);crs=sorted(set(re.findall(r"<CRS>([^<]+)</CRS>",s)))
    print("==",svc,len(s),"layers:",names[:40]);print("   crs:",crs[:30]);print("   formats:",re.findall(r"<Format>([^<]+)</Format>",s)[:12])
    print("   styles:",re.findall(r"<Style>\s*<Name>([^<]+)</Name>",s)[:10])
# try a tile at Sjusjoen, z14
import math
def tb(x,y,z):
    n=2**z;R=6378137;o=2*math.pi*R/2;s=2*o/n
    return (x*s-o, o-(y+1)*s, (x+1)*s-o, o-y*s)
lat,lng,z=61.08,10.72,14
x=int((lng+180)/360*2**z);y=int((1-math.log(math.tan(math.radians(lat))+1/math.cos(math.radians(lat)))/math.pi)/2*2**z)
bb=",".join("%.2f"%v for v in tb(x,y,z))
for svc,lay in [("wms.hoyde-dtm-nhm-topobathy-25833","skyggerelieff"),("wms.hoyde-dtm-nhm-topobathy-25833","DTM:skyggerelieff"),("wms.hoyde-dtm-nhm-25833","skyggerelieff"),("wms.hoyde-dtm-nhm-25833","DTM:skyggerelieff")]:
    u="https://wms.geonorge.no/skwms1/%s?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS=%s&STYLES=&CRS=EPSG:3857&BBOX=%s&WIDTH=256&HEIGHT=256&FORMAT=image/png&TRANSPARENT=TRUE"%(svc,lay,bb)
    try:d,ct=get(u,True);print("getmap",svc,lay,ct,len(d),d[:120] if not ct.startswith("image") else "")
    except Exception as e:print("getmap",svc,lay,"FEL",e)
print("cors check")
try:
    r=urllib.request.urlopen(urllib.request.Request("https://wms.geonorge.no/skwms1/wms.hoyde-dtm-nhm-25833?request=GetCapabilities&service=WMS",headers={"Origin":"https://hagstrom93.github.io",**UA}),timeout=60);print("ACAO:",r.headers.get("Access-Control-Allow-Origin"))
except Exception as e:print(e)
