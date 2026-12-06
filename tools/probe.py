import urllib.request,math,os
UA={"User-Agent":"sjusjokartan/1.0"}
os.makedirs("p",exist_ok=True)
def tb(x,y,z):
    n=2**z;o=math.pi*6378137;s=2*o/n
    return (x*s-o, o-(y+1)*s, (x+1)*s-o, o-y*s)
lat,lng=61.08,10.72
for z in (12,14,16):
  x=int((lng+180)/360*2**z);y=int((1-math.log(math.tan(math.radians(lat))+1/math.cos(math.radians(lat)))/math.pi)/2*2**z)
  bb=",".join("%.2f"%v for v in tb(x,y,z))
  for svc,lay in [("wms.hoyde-dtm-nhm-25833","NHM_DTM_25833:skyggerelieff"),("wms.hoyde-dtm-nhm-25833","NHM_DTM_25833"),("wms.fjellskygge","fjellskygge")]:
    ver,crs=("1.3.0","CRS=EPSG:3857") if "nhm" in svc else ("1.1.1","SRS=EPSG:3857")
    u="https://wms.geonorge.no/skwms1/%s?SERVICE=WMS&VERSION=%s&REQUEST=GetMap&LAYERS=%s&STYLES=&%s&BBOX=%s&WIDTH=256&HEIGHT=256&FORMAT=image/png&TRANSPARENT=TRUE"%(svc,ver,lay,crs,bb)
    try:
        import time;t=time.time();r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60);d=r.read()
        fn="p/%s_%s_z%d.png"%(svc.split(".")[1],lay.replace(":","_"),z);open(fn,"wb").write(d);print(fn,r.headers.get("Content-Type"),len(d),"%.2fs"%(time.time()-t))
    except Exception as e:print(svc,lay,z,"FEL",e)
