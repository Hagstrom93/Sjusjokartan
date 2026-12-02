# Sjusjoen by Hagström

Längdskidkarta över Sjusjøen med Hagströms mycket officiella namn, ställen att ha koll på, Birkenspåret och selfie-ställen. Familj och vänner kan sätta betyg och skriva kommentarer.

**Öppna kartan:** https://DITT-ANVÄNDARNAMN.github.io/sjusjokartan/

- **Tryck på en plats**, en triangel eller ett namn för att läsa mer. Håll fingret på kartan för att lägga till en egen plats.
- **Sök** med förstoringsglaset uppe till höger: skriv några bokstäver i ett namn och tryck på träffen.
- **Tryck på ett rött spår** för att se hur långt det är mellan korsningarna, och vad andra tycker om biten.
- **Betyg och kommentarer** (1–5 ★) på platser, sträckor och spårbitar. Det kräver lösenordet från Gustav.
- **Ny sträcka:** rita med fingret eller Apple Pencil längs ett spår. Linjen läggs automatiskt på spåret.
- **Röd ruta högst upp** betyder att du har ändringar som bara syns för dig. Tryck **Spara för alla**.
- **Spårstatus** öppnar sporet.no med dagens preppestatus.
- Filtrera med lagerknappen: bara ★4 och uppåt, avstånd mellan korsningar, vem som lagt till. Rita turer under *Rutter* och spela in turer under *Åk*.

**Admin** (den som har GitHub-nyckeln):
- Ändra de röda spåren: tryck på en spårbit → *Ta bort biten*, *Spåras sällan* eller *Rita nytt spår*.
- Ta bort kommentarer.
- Välj symbol för varje kategori: Inställningar → Admin → *Symboler på kartan*.
- På datorn ritar du med musen. Håll mellanslag (eller tryck *Flytta kartan*) för att flytta kartan, scrolla för att zooma.
- Ändra och ta bort allas platser.

Bakgrundskarta © [Kartverket](https://www.kartverket.no/) (CC BY 4.0). Spåren är ritade efter sporet.no. Kartan skall alltid läsas tillsammans med aktuell spårstatus på [sporet.no](https://sporet.no/).

## Filer
- `index.html` – appen.
- `platser.json` – platser, sträckor och ändringar av spåren. Uppdateras direkt från appen. Ladda inte upp den för hand.
- `omdomen.json` – betyg och kommentarer. Skapas av appen första gången någon sätter ett betyg.
- `bidrag.json` – skapas av appen när admin slår på lösenordet. Innehåller nyckeln krypterad med lösenordet.
