// GET /api/orders[?all=1] -> the orders, newest first. Without all=1: paid ones only (an order is
// "created" from the moment the customer opens PayPal's window until they pay).
import { json } from "../../../lib/auth.js";

export async function onRequestGet({ request, env }) {
  const all = new URL(request.url).searchParams.get("all") === "1";
  const rows = await env.DB.prepare(`SELECT * FROM orders ${all ? "" : "WHERE status != 'created'"} ORDER BY created DESC LIMIT 500`).all();
  return json({ orders: rows.results || [] });
}
