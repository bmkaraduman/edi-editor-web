// Cloudflare Pages Function: the product pages, /p/<id>/.
// Cloudflare Pages takes at most 20000 files a deployment, too few for a page file per product, so
// scripts/product_texts.py build_pages writes each product's head and body into
// dist/pdata/<first 3 id characters>.json and the page around them into dist/pdata/shell-<CC>.tpl;
// this puts the two together. A product without our texts gets 404.html with status 404 (the app
// still opens it in the browser; search engines leave it out), as before.
const ID = /^\/p\/([0-9a-f]{16})(\/?)$/;
const SHARD = 3;

async function notFound(env, url) {
  // an unknown path: Pages answers with 404.html and status 404
  const page = await env.ASSETS.fetch(new URL("/p-missing/", url));
  return new Response(page.body, { status: 404, headers: { "content-type": "text/html; charset=utf-8", "cache-control": "public, max-age=0, must-revalidate" } });
}

export async function onRequest({ request, env, next }) {
  const url = new URL(request.url);
  const m = url.pathname.match(ID);
  if (!m) return next();
  const id = m[1];
  if (!m[2]) return Response.redirect(`${url.origin}/p/${id}/${url.search}`, 301);
  const shard = await env.ASSETS.fetch(new URL(`/pdata/${id.slice(0, SHARD)}.json`, url));
  if (!shard.ok) return notFound(env, url);
  const row = (await shard.json())[id];
  if (!row) return notFound(env, url);
  const shell = await env.ASSETS.fetch(new URL(`/pdata/shell-${row.c}.tpl`, url));
  if (!shell.ok) return notFound(env, url);
  const page = (await shell.text())
    .replace("<!--HEAD-->", () => row.h)
    .replace("<!--PRODUCT-->", () => row.b)
    .replace('"product": "PRODUCT_ID"', () => `"product": "${id}"`);
  return new Response(request.method === "HEAD" ? null : page, {
    headers: { "content-type": "text/html; charset=utf-8", "cache-control": "public, max-age=0, must-revalidate" },
  });
}
