// POST /api/login {password} -> the cookie; DELETE /api/login signs out.
import { json, passwordOk, cookie } from "../../lib/auth.js";

export async function onRequestPost({ request, env }) {
  if (!env.PANEL_PASSWORD) return json({ error: "setup" }, 503);
  let b; try { b = await request.json(); } catch (e) { b = {}; }
  if (!(await passwordOk(env, b.password))) { await new Promise((r) => setTimeout(r, 1500)); return json({ error: "password" }, 401); }
  return json({ ok: true }, 200, { "set-cookie": await cookie(env) });
}
export const onRequestDelete = () => json({ ok: true }, 200, { "set-cookie": "gp=; Path=/; Max-Age=0; HttpOnly; Secure; SameSite=Strict" });
