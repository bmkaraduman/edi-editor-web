// Everything under /api needs the sign-in, except signing in itself.
import { json, signedIn } from "../../lib/auth.js";

export async function onRequest({ request, env, next }) {
  const path = new URL(request.url).pathname;
  if (path === "/api/login") return next();
  if (!(await signedIn(env, request))) return json({ error: "signin", setup: !env.PANEL_PASSWORD }, 401);
  if (request.method !== "GET" && request.headers.get("origin") && new URL(request.headers.get("origin")).host !== new URL(request.url).host) return json({ error: "origin" }, 403);
  return next();
}
