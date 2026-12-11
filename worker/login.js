/* Inloggningssidan: det enda man ser utan att vara inloggad. */
export const LOGIN_HTML = `<!doctype html><html lang="sv"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="robots" content="noindex,nofollow"><meta name="theme-color" content="#173226">
<title>Sjusjøen by Hagström</title>
<style>
*{box-sizing:border-box}html,body{margin:0;height:100%}
body{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;background:#173226;color:#14201a;display:flex;align-items:center;justify-content:center;padding:20px}
.card{background:#fbfaf6;border-radius:22px;padding:28px 24px 24px;width:100%;max-width:360px;box-shadow:0 10px 40px rgba(0,0,0,.35)}
.logo{font-size:34px;line-height:1}
h1{font-size:23px;margin:10px 0 4px;letter-spacing:-.01em}
p{margin:0 0 18px;color:#5b665f;font-size:15px}
label{display:block;font-weight:700;font-size:14px;margin:12px 0 6px}
input{width:100%;font:inherit;font-size:17px;padding:12px 14px;border:1.5px solid #d6dbd5;border-radius:12px;background:#fff;color:inherit}
input:focus{outline:none;border-color:#173226;box-shadow:0 0 0 3px rgba(23,50,38,.15)}
button{width:100%;margin-top:18px;font:inherit;font-size:17px;font-weight:800;padding:13px;border:0;border-radius:12px;background:#173226;color:#fff;cursor:pointer}
button:disabled{opacity:.6}
.err{color:#b3261e;font-weight:700;font-size:14px;min-height:20px;margin-top:10px}
small{display:block;margin-top:14px;color:#7a847d;font-size:13px}
@media (prefers-color-scheme:dark){.card{background:#1d2621;color:#eef2ee}p,small{color:#a9b3ac}input{background:#141b17;border-color:#36423b;color:#eef2ee}button{background:#e7efe9;color:#173226}}
</style></head><body>
<form class="card" id="f" autocomplete="on">
<div class="logo">⛷️</div><h1>Sjusjøen by Hagström</h1><p>Logga in för att se kartan.</p>
<label for="u">Användarnamn</label><input id="u" name="username" autocomplete="username" autocapitalize="words" required placeholder="Ditt förnamn, eller Gäst">
<label for="p">Lösenord</label><input id="p" name="password" type="password" autocomplete="current-password" required>
<button id="b">Logga in</button><div class="err" id="e"></div>
<small>Du förblir inloggad i ett halvår på den här enheten.</small>
</form>
<script>
const f=document.getElementById("f"),b=document.getElementById("b"),e=document.getElementById("e");
f.addEventListener("submit",async ev=>{ev.preventDefault();b.disabled=true;e.textContent="";
  const name=document.getElementById("u").value,pw=document.getElementById("p").value;
  try{const r=await fetch("/api/login",{method:"POST",credentials:"same-origin",headers:{"content-type":"application/json"},body:JSON.stringify({name,password:pw})});
    const j=await r.json().catch(()=>({}));
    if(!r.ok||!j.ok){e.textContent=j.error||"Det gick inte att logga in.";b.disabled=false;return;}
    /* family: the same password lets the map save for everyone; guests type theirs when they save */
    try{const k="sjusjokartan:bidrag",o=JSON.parse(localStorage.getItem(k)||"{}");
      if(j.guest){if(o.viaLogin){delete o.pw;delete o.viaLogin;}}else{o.name=j.name;o.pw=pw;o.viaLogin=true;}
      localStorage.setItem(k,JSON.stringify(o));}catch(x){}
    location.reload();
  }catch(x){e.textContent="Ingen kontakt. Prova igen när du har täckning.";b.disabled=false;}});
</script></body></html>`;
