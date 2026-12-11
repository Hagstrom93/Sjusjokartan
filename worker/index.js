/* Cloudflare Worker: hela kartan ligger bakom inloggningen.
   /api/...    inloggning (auth.js)
   utan kaka   inloggningssidan för sidvisningar, 401 för allt annat
   inloggad    kartans filer som vanligt */
import { api, who, json } from "./auth.js";
import { LOGIN_HTML } from "./login.js";
export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname.startsWith("/api/")) return api(request, env, url.pathname.slice(5));
    const u = await who(request, env);
    if (!u) {
      const page = request.mode === "navigate" || (request.headers.get("accept") || "").includes("text/html");
      if (page && request.method === "GET")
        return new Response(LOGIN_HTML, { status: 200, headers: { "content-type": "text/html; charset=utf-8", "cache-control": "no-store", "x-sj-login": "1", "x-robots-tag": "noindex" } });
      return json({ ok: false, login: true }, 401);
    }
    const r = await env.ASSETS.fetch(request);
    const h = new Headers(r.headers);
    h.set("cache-control", url.pathname.startsWith("/privat/") ? "private, no-store" : "private, no-cache");
    h.set("x-robots-tag", "noindex");
    return new Response(r.body, { status: r.status, headers: h });
  }
};
