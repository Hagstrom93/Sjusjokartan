# Tillfällig: visar hur källorna ser ut, så att tv.py kan läsa dem rätt.
import urllib.request,re,json,os
UA={"User-Agent":"sjusjokartan-tv/1.0 (privat familjekarta, en gang i veckan)"}
def get(u):
    r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40);return r.read().decode("utf-8","replace")
U={"ics_ev":"https://www.fis-ski.com/DB/services/public/icalendar-feed-fis-events.html?seasoncode=2027&sectorcode=CC&eventid=63004",
 "ics_wc":"https://www.fis-ski.com/DB/services/public/icalendar-feed-fis-events.html?seasoncode=2027&sectorcode=CC&categorycode=WC",
 "davos":"https://www.fis-ski.com/DB/general/event-details.html?sectorcode=CC&eventid=63004&seasoncode=2027",
 "svt":"https://www.svt.se/sport/skidskytte/varldscupen-i-skidskytte-20262027"}
S={}
for k,u in U.items():
    try:S[k]=get(u);print(k,len(S[k]))
    except Exception as e:print(k,"FEL",e)
for k in ["ics_ev","ics_wc"]:
    if k in S:print("=====",k);print(S[k][:3500])
if "davos" in S:
    s=S["davos"];i=s.find("raceid=");print("===== davos first row");print(re.sub(r"\n\s*\n","\n",s[i-2500:i+9000]))
if "svt" in S:
    s=S["svt"];t=re.sub(r"<[^>]+>","\n",s);t=re.sub(r"\n\s*\n+","\n",t);i=t.find("december");print("===== svt text");print(t[i-1500:i+3000])
    print("json-ld" , s.count("application/ld+json"), "next_data", s.count("__NEXT_DATA__"))
