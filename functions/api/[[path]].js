/* Inloggning till kartan: ett namn ur listan SJUSJO_NAMN och det gemensamma lösenordet SJUSJO_LOSENORD.
   Båda ställs in hos Cloudflare (Settings → Variables and Secrets), aldrig i koden.
   GET  /api/me      → {ok:true,name} eller {ok:false,names:[…]}
   POST /api/login   {name,password} → sätter en kaka som gäller 30 dagar
   POST /api/logout  → tar bort kakan */
const DAYS = 30, COOKIE = "sj";
const enc = new TextEncoder();
const b64u = buf => btoa(String.fromCharCode(...new Uint8Array(buf))).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
const json = (o, status = 200, headers = {}) => new Response(JSON.stringify(o), { status, headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store", ...headers } });
const names = env => String(env.SJUSJO_NAMN || "").split(",").map(s => s.trim()).filter(Boolean);
async function hmac(env, msg) {
  const k = await crypto.subtle.importKey("raw", enc.encode(String(env.SJUSJO_LOSENORD) + "|sjusjokartan-inlogg-v1"), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  return b64u(await crypto.subtle.sign("HMAC", k, enc.encode(msg)));
}
async function same(a, b) { /* constant time, via hashes */
  const [x, y] = await Promise.all([crypto.subtle.digest("SHA-256", enc.encode(a)), crypto.subtle.digest("SHA-256", enc.encode(b))]);
  const u = new Uint8Array(x), v = new Uint8Array(y); let d = 0; for (let i = 0; i < u.length; i++) d |= u[i] ^ v[i]; return d === 0;
}
export async function who(request, env) {
  if (!env.SJUSJO_LOSENORD) return null;
  const m = /(?:^|;\s*)sj=([A-Za-z0-9_-]+)\.([A-Za-z0-9_-]+)/.exec(request.headers.get("cookie") || "");
  if (!m) return null;
  if (!(await same(m[2], await hmac(env, m[1])))) return null;
  try {
    const p = JSON.parse(atob(m[1].replace(/-/g, "+").replace(/_/g, "/")));
    if (!p || p.exp < Date.now() / 1000 || !names(env).includes(p.n)) return null;
    return p.n;
  } catch (e) { return null; }
}
/* a simple brake on guessing: per running instance, at most 8 wrong tries per address in 10 minutes */
const tries = new Map();
function braked(ip) { const now = Date.now(), t = (tries.get(ip) || []).filter(x => now - x < 600000); tries.set(ip, t); return t.length >= 8; }
export async function onRequest({ request, env, params }) {
  const path = [].concat(params.path || []).join("/");
  const configured = !!(env.SJUSJO_LOSENORD && names(env).length);
  if (path === "me" && request.method === "GET") {
    const n = configured ? await who(request, env) : null;
    return n ? json({ ok: true, name: n }) : json({ ok: false, names: names(env), configured });
  }
  if (path === "login" && request.method === "POST") {
    if (!configured) return json({ ok: false, error: "Inloggningen är inte inställd än." }, 503);
    const ip = request.headers.get("cf-connecting-ip") || "?";
    if (braked(ip)) return json({ ok: false, error: "För många försök. Vänta en stund och prova igen." }, 429);
    let b = {}; try { b = await request.json(); } catch (e) {}
    const name = names(env).find(n => n.toLowerCase() === String(b.name || "").trim().toLowerCase());
    const okPw = await same(String(b.password || ""), String(env.SJUSJO_LOSENORD));
    if (!name || !okPw) {
      tries.get(ip).push(Date.now());
      await new Promise(r => setTimeout(r, 700));
      return json({ ok: false, error: "Fel namn eller lösenord." }, 401);
    }
    const payload = b64u(enc.encode(JSON.stringify({ n: name, exp: Math.floor(Date.now() / 1000) + DAYS * 86400 })));
    const cookie = COOKIE + "=" + payload + "." + (await hmac(env, payload)) + "; Path=/; Max-Age=" + DAYS * 86400 + "; HttpOnly; Secure; SameSite=Lax";
    return json({ ok: true, name }, 200, { "set-cookie": cookie });
  }
  if (path === "logout" && request.method === "POST") {
    return json({ ok: true }, 200, { "set-cookie": COOKIE + "=; Path=/; Max-Age=0; HttpOnly; Secure; SameSite=Lax" });
  }
  return json({ ok: false }, 404);
}
