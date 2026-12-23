// Shared by functions/api/shop/*: the personalised gifts' checkout (README.md, "Sipariş ve ödeme").
// Prices live in D1 (the panel sets them), never in the request; PayPal is talked to server-side.
export const json = (obj, status = 200) => new Response(JSON.stringify(obj), { status, headers: { "content-type": "application/json", "cache-control": "no-store" } });
export const SHIP_TO = ["DE", "NL", "BE"];
export const MAX_UPLOAD = 6 * 1024 * 1024;
export const IMAGE_TYPES = { "image/jpeg": "jpg", "image/png": "png", "image/webp": "webp" };

/** The products on sale: dist/partners/products.json, written by scripts/partners.py. */
export async function products(env, url) {
  const r = await env.ASSETS.fetch(new URL("/partners/products.json", url));
  return r.ok ? r.json() : {};
}

export async function settings(env) {
  const rows = (await env.DB.prepare("SELECT key, value FROM settings").all()).results || [];
  const s = Object.fromEntries(rows.map((r) => [r.key, r.value]));
  const base = parseInt(s["price:default"] || "2000", 10);
  return { price: (code) => parseInt(s[`price:${code}`] || base, 10), shipping: parseInt(s.shipping || "0", 10), raw: s };
}

export const ready = (env) => !!(env.PAYPAL_CLIENT_ID && env.PAYPAL_SECRET && env.DB);
export const money = (cents) => (cents / 100).toFixed(2);

export async function paypal(env, path, body) {
  const api = env.PAYPAL_API || "https://api-m.paypal.com";
  const tok = await fetch(`${api}/v1/oauth2/token`, {
    method: "POST", body: "grant_type=client_credentials",
    headers: { authorization: "Basic " + btoa(`${env.PAYPAL_CLIENT_ID}:${env.PAYPAL_SECRET}`), "content-type": "application/x-www-form-urlencoded" },
  });
  if (!tok.ok) throw new Error(`paypal token ${tok.status}`);
  const { access_token } = await tok.json();
  const r = await fetch(api + path, { method: "POST", headers: { authorization: `Bearer ${access_token}`, "content-type": "application/json" }, body: body ? JSON.stringify(body) : undefined });
  const data = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(`paypal ${path} ${r.status} ${data.name || ""}`);
  return data;
}

export function orderId() {
  const abc = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"; const b = crypto.getRandomValues(new Uint8Array(8));
  return "GD-" + [...b].map((x) => abc[x % abc.length]).join("");
}
