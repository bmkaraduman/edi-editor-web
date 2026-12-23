// POST /api/orders/<id> {status?, admin_note?} -> the order's state and our note on it.
import { json } from "../../../lib/auth.js";

const STATES = ["paid", "in_work", "shipped", "cancelled"];
export async function onRequestPost({ request, env, params }) {
  let b; try { b = await request.json(); } catch (e) { return json({ error: "body" }, 400); }
  const o = await env.DB.prepare("SELECT id, status FROM orders WHERE id = ?").bind(params.id).first();
  if (!o) return json({ error: "order" }, 404);
  if (b.status != null && (!STATES.includes(b.status) || o.status === "created")) return json({ error: "status" }, 400);
  await env.DB.prepare("UPDATE orders SET status = COALESCE(?, status), admin_note = COALESCE(?, admin_note) WHERE id = ?")
    .bind(b.status ?? null, b.admin_note != null ? String(b.admin_note).slice(0, 1000) : null, o.id).run();
  return json({ ok: true });
}
