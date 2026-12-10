/* Cloudflare Worker: serverar kartans filer och sköter inloggningen.
   /api/...    inloggning (se auth.js)
   /privat/... bara för inloggade
   allt annat  kartan som vanligt, öppen för alla */
import { api, who } from "./auth.js";
export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname.startsWith("/api/")) return api(request, env, url.pathname.slice(5));
    if (url.pathname.startsWith("/privat/")) {
      if (!(await who(request, env)))
        return new Response(JSON.stringify({ ok: false, login: true }), { status: 401, headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" } });
      const r = await env.ASSETS.fetch(request);
      const h = new Headers(r.headers); h.set("cache-control", "private, no-store");
      return new Response(r.body, { status: r.status, headers: h });
    }
    return env.ASSETS.fetch(request);
  }
};
