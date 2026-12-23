// GET /api/shop/config -> what a product page needs to sell: PayPal's client id (null while the
// checkout is not set up), the prices and the shipping fee the panel has set.
import { json, products, settings, ready, SHIP_TO } from "../../../shop/lib.js";

export async function onRequestGet({ request, env }) {
  if (!env.DB) return json({ paypal: null, prices: {}, shipping: 0, currency: "EUR", ship_to: SHIP_TO });
  const [all, s] = await Promise.all([products(env, request.url), settings(env)]);
  return json({ paypal: ready(env) ? env.PAYPAL_CLIENT_ID : null, currency: "EUR", shipping: s.shipping, ship_to: SHIP_TO,
    prices: Object.fromEntries(Object.keys(all).map((code) => [code, s.price(code)])) });
}
