import urllib.request,math,os
UA={"User-Agent":"sjusjokartan/1.0"}
os.makedirs("p",exist_ok=True)
def tb(x,y,z):
    n=2**z;o=math.pi*6378137;s=2*o/n
    return (x*s-o, o-(y+1)*s, (x+1)*s-o, o-y*s)
lat,lng=61.135,10.70
for z in (13,15):
  X=int((lng+180)/360*2**z);Y=int((1-math.log(math.tan(math.radians(lat))+1/math.cos(math.radians(lat)))/math.pi)/2*2**z)
  for dx in (0,1):
   for dy in (0,1):
    x,y=X+dx,Y+dy;bb=",".join("%.2f"%v for v in tb(x,y,z))
    for name,u in [("hs","https://wms.geonorge.no/skwms1/wms.hoyde-dtm-nhm-25833?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS=NHM_DTM_25833:skyggerelieff&STYLES=&CRS=EPSG:3857&BBOX=%s&WIDTH=256&HEIGHT=256&FORMAT=image/png"%bb),
                   ("gr","https://cache.kartverket.no/v1/wmts/1.0.0/topograatone/default/webmercator/%d/%d/%d.png"%(z,y,x)),
                   ("co","https://cache.kartverket.no/v1/wmts/1.0.0/topo/default/webmercator/%d/%d/%d.png"%(z,y,x))]:
        try:d=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read();open("p/%s_%d_%d_%d.png"%(name,z,dx,dy),"wb").write(d)
        except Exception as e:print(name,z,e)
