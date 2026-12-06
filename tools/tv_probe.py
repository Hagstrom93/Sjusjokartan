# Tillfällig: visar hur FIS- och IBU-sidorna ser ut, så att tv.py kan läsa dem rätt.
import urllib.request,re,json,os
UA={"User-Agent":"sjusjokartan-tv/1.0 (privat familjekarta, en gang i veckan)"}
def get(u):
    r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40);return r.read().decode("utf-8","replace")
os.makedirs("probe",exist_ok=True)
U={"cal":"https://www.fis-ski.com/DB/cross-country/calendar-results.html?eventselection=&place=&sectorcode=CC&seasoncode=2027&categorycode=WC&disciplinecode=&gendercode=&racedate=&racecodex=&nationcode=&seasonmonth=12-2026&saveselection=-1&seasonselection=",
 "cal2":"https://www.fis-ski.com/DB/cross-country/calendar-results.html?sectorcode=CC&seasoncode=2027&categorycode=WC",
 "ev":"https://www.fis-ski.com/DB/general/event-details.html?sectorcode=CC&eventid=63147&seasoncode=2027",
 "ibu":"https://biathlonresults.com/modules/sportapi/api/Events?SeasonId=2627&Level=1"}
for k,u in U.items():
    try:s=get(u)
    except Exception as e:print(k,"FEL",e);continue
    open("probe/"+k+".txt","w").write(s);print(k,len(s))
try:
    ev=json.loads(open("probe/ibu.txt").read());print(json.dumps(ev[:3],ensure_ascii=False)[:1500])
    e=[x for x in ev if x.get("StartDate","")>="2026-12-08"][0]
    c=get("https://biathlonresults.com/modules/sportapi/api/Competitions?EventId="+e["EventId"]);open("probe/ibu_comp.txt","w").write(c);print(c[:2500])
except Exception as ex:print("ibu fel",ex)
for k in ["cal","cal2","ev"]:
    try:s=open("probe/"+k+".txt").read()
    except:continue
    i=s.find("eventid=");print("==",k,"eventid links:",sorted(set(re.findall(r'eventid=(\d+)',s)))[:40])
    j=s.find("Davos") if k!="ev" else s.find("0715")
    print(s[max(0,j-3000):j+2500] if j>0 else s[:3000])
