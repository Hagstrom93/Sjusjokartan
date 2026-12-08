/* Allt under /privat/ (bidrag.json och senare spårstatus) kräver inloggning. */
import { who } from "../api/[[path]].js";
export async function onRequest(ctx) {
  const n = await who(ctx.request, ctx.env);
  if (!n) return new Response(JSON.stringify({ ok: false, login: true }), { status: 401, headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" } });
  const r = await ctx.next();
  const h = new Headers(r.headers); h.set("cache-control", "private, no-store");
  return new Response(r.body, { status: r.status, headers: h });
}
