/* Inloggning till kartan. Allt ställs in hos Cloudflare (Settings → Variables and Secrets), aldrig i koden:
   SJUSJO_NAMN      förnamnen som får logga in, med komma emellan (Text)
   SJUSJO_LOSENORD  familjens gemensamma lösenord (Secret) – samma som lösenordet för att spara för alla
   SJUSJO_GASTLOSEN lösenordet för användaren "Gäst" (Secret)
   GET  /api/me      → {ok:true,name,guest} eller {ok:false}
   POST /api/login   {name,password} → sätter en kaka som gäller i ett halvår
   POST /api/logout  → tar bort kakan */
const DAYS = 183, COOKIE = "sj";
export const GUEST = "Gäst";
const enc = new TextEncoder();
const b64u = buf => btoa(String.fromCharCode(...new Uint8Array(buf))).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
export const json = (o, status = 200, headers = {}) => new Response(JSON.stringify(o), { status, headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store", ...headers } });
const names = env => String(env.SJUSJO_NAMN || "").split(",").map(s => s.trim()).filter(Boolean);
const fold = s => String(s || "").trim().toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "");
async function hmac(env, msg) {
  const k = await crypto.subtle.importKey("raw", enc.encode(String(env.SJUSJO_LOSENORD) + "|" + String(env.SJUSJO_GASTLOSEN || "") + "|sjusjokartan-inlogg-v2"), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  return b64u(await crypto.subtle.sign("HMAC", k, enc.encode(msg)));
}
async function same(a, b) { /* constant time, via hashes */
  const [x, y] = await Promise.all([crypto.subtle.digest("SHA-256", enc.encode(a)), crypto.subtle.digest("SHA-256", enc.encode(b))]);
  const u = new Uint8Array(x), v = new Uint8Array(y); let d = 0; for (let i = 0; i < u.length; i++) d |= u[i] ^ v[i]; return d === 0;
}
/* who is logged in: {name, guest} or null */
export async function who(request, env) {
  if (!env.SJUSJO_LOSENORD) return null;
  const m = /(?:^|;\s*)sj=([A-Za-z0-9_-]+)\.([A-Za-z0-9_-]+)/.exec(request.headers.get("cookie") || "");
  if (!m) return null;
  if (!(await same(m[2], await hmac(env, m[1])))) return null;
  try {
    const p = JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(m[1].replace(/-/g, "+").replace(/_/g, "/")), c => c.charCodeAt(0))));
    if (!p || p.exp < Date.now() / 1000) return null;
    if (p.g) return env.SJUSJO_GASTLOSEN ? { name: GUEST, guest: true } : null;
    return names(env).includes(p.n) ? { name: p.n, guest: false } : null;
  } catch (e) { return null; }
}
/* a simple brake on guessing: per running instance, at most 8 wrong tries per address in 10 minutes */
const tries = new Map();
function braked(ip) { const now = Date.now(), t = (tries.get(ip) || []).filter(x => now - x < 600000); tries.set(ip, t); return t.length >= 8; }
export async function api(request, env, path) {
  const configured = !!(env.SJUSJO_LOSENORD && names(env).length);
  if (path === "me" && request.method === "GET") {
    const u = configured ? await who(request, env) : null;
    return u ? json({ ok: true, name: u.name, guest: u.guest }) : json({ ok: false, configured });
  }
  if (path === "login" && request.method === "POST") {
    if (!configured) return json({ ok: false, error: "Inloggningen är inte inställd än." }, 503);
    const ip = request.headers.get("cf-connecting-ip") || "?";
    if (braked(ip)) return json({ ok: false, error: "För många försök. Vänta en stund och prova igen." }, 429);
    let b = {}; try { b = await request.json(); } catch (e) {}
    const typed = fold(b.name), pw = String(b.password || "");
    let user = null;
    if ((typed === "gast" || typed === "guest") && env.SJUSJO_GASTLOSEN && await same(pw, String(env.SJUSJO_GASTLOSEN))) user = { name: GUEST, guest: true };
    else {
      const n = names(env).find(x => fold(x) === typed);
      if (n && await same(pw, String(env.SJUSJO_LOSENORD))) user = { name: n, guest: false };
    }
    if (!user) {
      tries.get(ip).push(Date.now());
      await new Promise(r => setTimeout(r, 700));
      return json({ ok: false, error: "Fel användarnamn eller lösenord." }, 401);
    }
    const payload = b64u(enc.encode(JSON.stringify(user.guest ? { g: 1, exp: Math.floor(Date.now() / 1000) + DAYS * 86400 } : { n: user.name, exp: Math.floor(Date.now() / 1000) + DAYS * 86400 })));
    const cookie = COOKIE + "=" + payload + "." + (await hmac(env, payload)) + "; Path=/; Max-Age=" + DAYS * 86400 + "; HttpOnly; Secure; SameSite=Lax";
    return json({ ok: true, name: user.name, guest: user.guest }, 200, { "set-cookie": cookie });
  }
  if (path === "logout" && request.method === "POST") {
    return json({ ok: true }, 200, { "set-cookie": COOKIE + "=; Path=/; Max-Age=0; HttpOnly; Secure; SameSite=Lax" });
  }
  return json({ ok: false }, 404);
}
