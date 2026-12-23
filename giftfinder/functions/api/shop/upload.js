// POST /api/shop/upload (the picture as the body, content-type image/jpeg|png|webp) -> {id}
// The customer's own picture for a design. Kept 60 days; the order's payment makes it permanent.
import { json, MAX_UPLOAD, IMAGE_TYPES } from "../../../shop/lib.js";

export async function onRequestPost({ request, env }) {
  const type = (request.headers.get("content-type") || "").split(";")[0].trim();
  if (!IMAGE_TYPES[type] || !env.UPLOADS) return json({ error: "type" }, 415);
  if (parseInt(request.headers.get("content-length") || "0", 10) > MAX_UPLOAD) return json({ error: "size" }, 413);
  const body = await request.arrayBuffer();
  if (!body.byteLength || body.byteLength > MAX_UPLOAD) return json({ error: "size" }, 413);
  const b = new Uint8Array(body.slice(0, 12));           // the file must be what its type says
  const sig = type === "image/jpeg" ? b[0] === 0xff && b[1] === 0xd8 : type === "image/png" ? b[0] === 0x89 && b[1] === 0x50 : b[8] === 0x57 && b[9] === 0x45;
  if (!sig) return json({ error: "type" }, 415);
  const id = crypto.randomUUID() + "." + IMAGE_TYPES[type];
  await env.UPLOADS.put(id, body, { expirationTtl: 60 * 86400, metadata: { type, size: body.byteLength, at: Date.now() } });
  return json({ id });
}
