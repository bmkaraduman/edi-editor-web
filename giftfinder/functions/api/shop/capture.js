// POST /api/shop/capture {paypal} -> {id, status}
// After the customer approved the payment: takes the money and marks the order paid, with the
// buyer and the delivery address PayPal gives. An order is only "paid" when PayPal says COMPLETED
// for the amount we asked for.
import { json, ready, paypal, money } from "../../../shop/lib.js";

export async function onRequestPost({ request, env }) {
  if (!ready(env)) return json({ error: "closed" }, 503);
  let b; try { b = await request.json(); } catch (e) { return json({ error: "body" }, 400); }
  const ppId = String(b.paypal || "");
  if (!/^[A-Z0-9]{10,30}$/.test(ppId)) return json({ error: "order" }, 400);
  const o = await env.DB.prepare("SELECT * FROM orders WHERE paypal_order = ?").bind(ppId).first();
  if (!o) return json({ error: "order" }, 404);
  if (o.status !== "created") return json({ id: o.id, status: o.status });
  let pp; try { pp = await paypal(env, `/v2/checkout/orders/${ppId}/capture`); } catch (e) { return json({ error: "paypal" }, 502); }
  const unit = (pp.purchase_units || [])[0] || {}; const cap = ((unit.payments || {}).captures || [])[0] || {};
  const okAmount = cap.amount && cap.amount.currency_code === "EUR" && cap.amount.value === money(o.item_cents + o.ship_cents);
  if (pp.status !== "COMPLETED" || cap.status !== "COMPLETED" || !okAmount) return json({ error: "payment", status: cap.status || pp.status }, 402);
  const payer = pp.payer || {}; const ship = unit.shipping || {};
  const name = (ship.name && ship.name.full_name) || [payer.name && payer.name.given_name, payer.name && payer.name.surname].filter(Boolean).join(" ");
  await env.DB.prepare("UPDATE orders SET status = 'paid', paid = ?, paypal_capture = ?, payer_name = ?, payer_email = ?, ship_to = ? WHERE id = ?")
    .bind(Math.floor(Date.now() / 1000), cap.id || "", name || "", payer.email_address || "", JSON.stringify(ship.address || {}), o.id).run();
  for (const key of [o.upload, o.mockup]) {              // the pictures now belong to an order: keep them
    if (!key) continue;
    const f = await env.UPLOADS.getWithMetadata(key, "arrayBuffer");
    if (f.value) await env.UPLOADS.put(key, f.value, { metadata: Object.assign({}, f.metadata, { order: o.id }) });
  }
  return json({ id: o.id, status: "paid" });
}
