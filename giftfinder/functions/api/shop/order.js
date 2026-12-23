// POST /api/shop/order {code, cc, lang, mode: "text"|"image", text, upload, note} -> {id, paypal}
// Called when the customer presses the PayPal button: stores the order with its design and opens
// a PayPal order for the price the panel has set.
import { json, products, settings, ready, paypal, orderId, money, SHIP_TO } from "../../../shop/lib.js";

const clean = (s, n) => String(s || "").replace(/[\u0000-\u0008\u000b-\u001f]/g, "").trim().slice(0, n);

export async function onRequestPost({ request, env }) {
  if (!ready(env)) return json({ error: "closed" }, 503);
  let b; try { b = await request.json(); } catch (e) { return json({ error: "body" }, 400); }
  const all = await products(env, request.url); const prod = all[b.code];
  if (!prod) return json({ error: "product" }, 400);
  const mode = b.mode === "image" ? "image" : "text";
  const text = clean(b.text, 300), note = clean(b.note, 600), upload = clean(b.upload, 60);
  if (mode === "text" && !text) return json({ error: "text" }, 400);
  if (mode === "image" && !(/^[0-9a-f-]{36}\.(jpg|png|webp)$/.test(upload) && (await env.UPLOADS.getWithMetadata(upload, "stream")).metadata)) return json({ error: "upload" }, 400);
  const s = await settings(env); const item = s.price(b.code), ship = s.shipping;
  const lang = prod.title[b.lang] ? b.lang : "de"; const id = orderId();
  let pp;
  try {
    pp = await paypal(env, "/v2/checkout/orders", {
      intent: "CAPTURE",
      purchase_units: [{
        reference_id: id, custom_id: id, description: prod.title[lang].slice(0, 127),
        amount: { currency_code: "EUR", value: money(item + ship), breakdown: { item_total: { currency_code: "EUR", value: money(item) }, shipping: { currency_code: "EUR", value: money(ship) } } },
        items: [{ name: prod.title[lang].slice(0, 127), quantity: "1", unit_amount: { currency_code: "EUR", value: money(item) }, category: "PHYSICAL_GOODS" }],
      }],
      payment_source: { paypal: { experience_context: { brand_name: "giftdetect.com", shipping_preference: "GET_FROM_FILE", user_action: "PAY_NOW", locale: lang === "nl" ? "nl-NL" : "de-DE" } } },
    });
  } catch (e) { return json({ error: "paypal" }, 502); }
  await env.DB.prepare("INSERT INTO orders (id, created, status, code, title, cc, lang, mode, text, upload, note, item_cents, ship_cents, currency, paypal_order) VALUES (?, ?, 'created', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'EUR', ?)")
    .bind(id, Math.floor(Date.now() / 1000), b.code, prod.title.de || prod.title[lang], SHIP_TO.includes(b.cc) ? b.cc : "", lang, mode, mode === "text" ? text : "", mode === "image" ? upload : "", note, item, ship, pp.id).run();
  return json({ id, paypal: pp.id });
}
