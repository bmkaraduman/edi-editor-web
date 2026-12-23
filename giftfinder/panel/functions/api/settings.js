// GET /api/settings -> the products with their prices (cents) and the shipping fee
// POST /api/settings {prices: {code: cents}, shipping: cents} -> sets them; the shop uses them at once.
import { json } from "../../lib/auth.js";

async function read(env) {
  const rows = (await env.DB.prepare("SELECT key, value FROM settings").all()).results || [];
  return Object.fromEntries(rows.map((r) => [r.key, r.value]));
}
export async function onRequestGet({ env }) {
  const s = await read(env); const base = parseInt(s["price:default"] || "2000", 10);
  const r = await fetch(`${env.SITE}/partners/products.json`); const products = r.ok ? await r.json() : {};
  return json({ shipping: parseInt(s.shipping || "0", 10), site: env.SITE,
    products: Object.entries(products).map(([code, p]) => ({ code, title: p.title.de || Object.values(p.title)[0], image: env.SITE + p.image, cents: parseInt(s[`price:${code}`] || base, 10) })) });
}
export async function onRequestPost({ request, env }) {
  let b; try { b = await request.json(); } catch (e) { return json({ error: "body" }, 400); }
  const ok = (n) => Number.isInteger(n) && n >= 0 && n <= 500000; const set = [];
  for (const [code, cents] of Object.entries(b.prices || {})) { if (!/^[A-Za-z0-9_-]{5,20}$/.test(code) || !ok(cents) || cents < 100) return json({ error: "price", code }, 400); set.push([`price:${code}`, cents]); }
  if (b.shipping != null) { if (!ok(b.shipping)) return json({ error: "shipping" }, 400); set.push(["shipping", b.shipping]); }
  if (set.length) await env.DB.batch(set.map(([k, v]) => env.DB.prepare("INSERT INTO settings (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value").bind(k, String(v))));
  return json({ ok: true });
}
