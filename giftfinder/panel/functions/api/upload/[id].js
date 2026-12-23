// GET /api/upload/<id> -> the picture a customer uploaded for their design.
export async function onRequestGet({ env, params }) {
  if (!/^[0-9a-f-]{36}\.(jpg|png|webp)$/.test(params.id)) return new Response("not found", { status: 404 });
  const f = await env.UPLOADS.getWithMetadata(params.id, "stream");
  if (!f.value) return new Response("not found", { status: 404 });
  return new Response(f.value, { headers: { "content-type": (f.metadata && f.metadata.type) || "application/octet-stream", "cache-control": "private, max-age=3600", "content-disposition": `inline; filename="${params.id}"`, "x-content-type-options": "nosniff" } });
}
