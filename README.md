# Sjusjoen by Hagström

Längdskidkarta över Sjusjøen med Hagströms mycket officiella namn, ställen att ha koll på, Birkenspåret och selfie-ställen. Familj och vänner kan sätta betyg och skriva kommentarer.

**Öppna kartan:** https://DITT-ANVÄNDARNAMN.github.io/sjusjokartan/

- **Tryck på en plats**, en triangel eller ett namn för att läsa mer. Håll fingret på kartan för att lägga till en egen plats.
- **Tryck på ett rött spår** för att se hur långt det är mellan korsningarna, och vad andra tycker om biten.
- **Betyg och kommentarer** (1–5 ★) på platser, segment och spårbitar. Det kräver lösenordet från Gustav.
- **Nytt segment:** tryck på spårbitarna som hör till en namngiven del av spåret. Segment får en mörk kant längs spåret och syns när man zoomat in.
- **Röd ruta högst upp** betyder att du har ändringar som bara syns för dig. Tryck **Spara för alla**.
- **Spårstatus** öppnar sporet.no med dagens preppestatus.
- Filtrera med lagerknappen: bara ★4 och uppåt, avstånd mellan korsningar, vem som lagt till. Rita turer under *Rutter* och spela in turer under *Åk*.
- **Generera runda** (under *Rutter*): välj längd eller tid, hur kuperat det får vara och vad du vill ha längs vägen (selfieställen, fika, stjärnmärkta spår, Hagströms segment, tuffa uppförsbackar, långa utförslöpor, undvik varningar), så föreslår kartan tre slingor från hyttan, din position eller en punkt du pekar ut. Varje runda visar en lista över det du passerar, i ordning med kilometer.
- **Höjdprofil och tid** på rutter, spårbitar och medan du åker, räknat med ditt tempo (Lugnt med barn, Normalt, Träning – går att ändra).
- **Vintersport på TV:** TV-knappen visar dagens världscup i längdskidor och skidskytte med svenska tider, och de närmaste tävlingsdagarna. Tablån ligger i `tv.json` och uppdateras för hand.
- **Terrängskuggning** gör backar och dalar lättare att se. Slå på under lagerknappen.
- **Väder** vid hyttan: knappen med sol och moln. Timme för timme i dag och i morgon, och de kommande dagarna.
- **Offline:** kartan fungerar utan täckning. Lägg den gärna på hemskärmen och ladda ner hela området under Inställningar → Offline. Det du sparar utan täckning skickas av sig själv när du får nät.

**Admin** (den som har GitHub-nyckeln):
- Ändra de röda spåren: tryck på en spårbit → *Ta bort biten*, *Spåras sällan / transit* eller *Rita nytt spår*.
- Ta bort kommentarer.
- Välj symbol för varje kategori: Inställningar → Admin → *Symboler på kartan*.
- På datorn ritar du med musen. Håll mellanslag (eller tryck *Flytta kartan*) för att flytta kartan, scrolla för att zooma.
- Ändra och ta bort allas platser.

Bakgrundskarta, terrängskuggning och höjddata © [Kartverket](https://www.kartverket.no/) (CC BY 4.0). Väderdata från [MET Norway](https://www.met.no/) (CC BY 4.0). Spåren är ritade efter sporet.no. Kartan skall alltid läsas tillsammans med aktuell spårstatus på [sporet.no](https://sporet.no/).

## Filer
- `index.html` – appen.
- `platser.json` – platser, segment och ändringar av spåren. Uppdateras direkt från appen. Ladda inte upp den för hand.
- `omdomen.json` – betyg och kommentarer. Skapas av appen första gången någon sätter ett betyg.
- `rutter.json` – delade rutter.
- `privat/` – sådant som bara inloggade ser, t.ex. `bidrag.json` (krypterad nyckel för att spara för alla).
- `worker/` och `wrangler.jsonc` – Cloudflare Worker: hela kartan ligger bakom en inloggningssida. Familjen loggar in med förnamn (listan `SJUSJO_NAMN`) och det gemensamma lösenordet `SJUSJO_LOSENORD`, gäster med användarnamnet Gäst och `SJUSJO_GASTLOSEN`. Allt ställs in hos Cloudflare. `.assetsignore` håller koden och verktygen utanför sajten.
- `tv.json` – tablå för längd och skidskytte på TV, sammanställd för hand ur SVT:s och Viaplays tablåer.
- `hojd.json` – höjder längs spåren från Kartverket, gjord en gång av *Actions → Höjddata för spåren* (`tools/hojd.py`). Spår som ritas senare får sina höjder direkt från Kartverket när de visas.
- `privat/garmin/Sjusjokartan.img` – spåren, segmenten och platserna som en genomskinlig karta för Garmin-klockor. Byggs om automatiskt av *Actions → Garmin-karta* (`tools/garmin/`, mkgmap) när platser.json eller appen ändras. Instruktioner finns under Inställningar → Garmin-klocka i appen.
- `sw.js`, `manifest.webmanifest`, `icon-*.png` – gör att kartan fungerar offline och kan läggas på hemskärmen.
