// The panel's sign-in: one password (the secret PANEL_PASSWORD), a signed cookie for 7 days.
const enc = new TextEncoder();
const hex = (buf) => [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, "0")).join("");
export const json = (obj, status = 200, headers = {}) => new Response(JSON.stringify(obj), { status, headers: Object.assign({ "content-type": "application/json", "cache-control": "no-store" }, headers) });

async function sign(env, text) {
  const key = await crypto.subtle.importKey("raw", enc.encode("giftdetect-panel:" + env.PANEL_PASSWORD), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  return hex(await crypto.subtle.sign("HMAC", key, enc.encode(text)));
}
const same = (a, b) => { if (a.length !== b.length) return false; let d = 0; for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i); return d === 0; };

export async function passwordOk(env, given) {
  if (!env.PANEL_PASSWORD || typeof given !== "string") return false;
  const [a, b] = await Promise.all([crypto.subtle.digest("SHA-256", enc.encode(given)), crypto.subtle.digest("SHA-256", enc.encode(env.PANEL_PASSWORD))]);
  return same(hex(a), hex(b));
}
export async function cookie(env) {
  const exp = String(Date.now() + 7 * 86400e3);
  return `gp=${exp}.${await sign(env, exp)}; Path=/; Max-Age=${7 * 86400}; HttpOnly; Secure; SameSite=Strict`;
}
export async function signedIn(env, request) {
  const m = (request.headers.get("cookie") || "").match(/(?:^|;\s*)gp=(\d+)\.([0-9a-f]{64})/);
  return !!(m && env.PANEL_PASSWORD && Number(m[1]) > Date.now() && same(m[2], await sign(env, m[1])));
}
