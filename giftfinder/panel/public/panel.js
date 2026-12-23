/* giftdetect panel: the orders of the personalised gifts and their prices (functions/api). */
const $ = (id) => document.getElementById(id);
const api = async (path, opts) => { const r = await fetch(path, opts); const data = await r.json().catch(() => ({})); if (r.status === 401) { show(data.setup ? "setup" : "login"); throw new Error("signin"); } if (!r.ok) throw new Error(data.error || r.status); return data; };
const post = (path, body) => api(path, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(body) });
const STATES = { paid: "Ödendi", in_work: "Hazırlanıyor", shipped: "Gönderildi", cancelled: "İptal", created: "Ödenmedi" };
const eur = (c) => new Intl.NumberFormat("tr-TR", { style: "currency", currency: "EUR" }).format(c / 100);
const when = (s) => (s ? new Date(s * 1000).toLocaleString("tr-TR", { dateStyle: "medium", timeStyle: "short" }) : "");
const el = (tag, props, ...kids) => { const e = Object.assign(document.createElement(tag), props || {}); e.append(...kids.filter((k) => k != null)); return e; };

function show(name) {
  ["login", "setup", "orders", "prices"].forEach((id) => { $(id).hidden = id !== name; });
  $("nav").hidden = name === "login" || name === "setup";
  document.querySelectorAll("nav [data-tab]").forEach((b) => b.classList.toggle("on", b.dataset.tab === name));
}
function address(o) {
  let a = {}; try { a = JSON.parse(o.ship_to || "{}"); } catch (e) { /* none */ }
  return [o.payer_name, a.address_line_1, a.address_line_2, [a.postal_code, a.admin_area_2].filter(Boolean).join(" "), a.admin_area_1, a.country_code].filter(Boolean).join("\n");
}
function orderCard(o) {
  const design = el("div", { className: "design" });
  const shot = (key, label) => { const src = `/api/upload/${key}`; design.append(el("figure", {}, el("img", { src, alt: "" }), el("a", { href: src, target: "_blank", textContent: label }))); };
  if (o.mockup) shot(o.mockup, "Ürün üzerinde · aç");
  if (o.mode === "image" && o.upload) shot(o.upload, "Basılacak resim · aç / indir");
  else design.append(el("p", { className: "words", textContent: o.text || "" }));
  let opt = {}; try { opt = JSON.parse(o.options || "{}"); } catch (e) { /* none */ }
  const dl = el("dl"); const row = (k, v) => { if (v) dl.append(el("dt", { textContent: k }), el("dd", { textContent: v, style: "white-space:pre-wrap" })); };
  row("Sipariş no", o.id); row("Tarih", when(o.paid || o.created)); row("Tutar", `${eur(o.item_cents + o.ship_cents)}${o.ship_cents ? ` (kargo ${eur(o.ship_cents)})` : ""}`);
  row("Tasarım", o.mode === "image" ? "Resim" : "Yazı"); row("Renk", opt.color); row("Beden", opt.size); row("Yazı rengi", opt.text_color); row("Arka plan", opt.background_removed ? "Müşteri kaldırdı (şeffaf PNG)" : ""); row("Müşteri notu", o.note); row("Müşteri", o.payer_email); row("Adres", address(o)); row("Ülke / dil", [o.cc, o.lang].filter(Boolean).join(" / ")); row("PayPal", o.paypal_capture || o.paypal_order);
  const sel = el("select", {}, ...Object.entries(STATES).filter(([k]) => k !== "created").map(([k, v]) => el("option", { value: k, textContent: v, selected: k === o.status })));
  const note = el("textarea", { placeholder: "Kendi notumuz", value: o.admin_note || "" }); const msg = el("p", { className: "msg ok", hidden: true, textContent: "Kaydedildi" });
  const save = el("button", { textContent: "Kaydet", onclick: async () => { await post(`/api/orders/${o.id}`, o.status === "created" ? { admin_note: note.value } : { status: sel.value, admin_note: note.value }); msg.hidden = false; setTimeout(loadOrders, 600); } });
  return el("article", { className: "card order" }, design, el("div", {}, el("h2", {}, o.title, el("span", { className: `tag ${o.status}`, textContent: STATES[o.status] || o.status })), dl), el("div", { className: "side" }, o.status === "created" ? null : sel, note, save, msg));
}
async function loadOrders() {
  const { orders } = await api(`/api/orders${$("all").checked ? "?all=1" : ""}`); show("orders");
  const paid = orders.filter((o) => o.status !== "created" && o.status !== "cancelled");
  $("sum").textContent = `${paid.length} sipariş · ${eur(paid.reduce((n, o) => n + o.item_cents + o.ship_cents, 0))}`;
  $("list").replaceChildren(...(orders.length ? orders.map(orderCard) : [el("p", { className: "empty card", textContent: "Henüz sipariş yok." })]));
}
async function loadPrices() {
  const s = await api("/api/settings"); show("prices"); $("shipping").value = (s.shipping / 100).toFixed(2);
  $("price-list").replaceChildren(...s.products.map((p) => el("div", { className: "prod" }, el("img", { src: p.image, alt: "" }), el("span", { textContent: p.title }), el("input", { type: "number", min: "1", step: "0.01", required: true, value: (p.cents / 100).toFixed(2) , name: p.code }))));
}
$("login").onsubmit = async (e) => {
  e.preventDefault(); $("login-msg").hidden = true;
  const r = await fetch("/api/login", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ password: $("pw").value }) });
  if (r.ok) { $("pw").value = ""; loadOrders().catch(() => {}); } else { $("login-msg").hidden = false; $("login-msg").textContent = r.status === 503 ? "Parola henüz ayarlanmadı." : "Parola yanlış."; }
};
$("price-form").onsubmit = async (e) => {
  e.preventDefault(); const cents = (v) => Math.round(parseFloat(v) * 100); const m = $("price-msg");
  const prices = Object.fromEntries([...document.querySelectorAll("#price-list input")].map((i) => [i.name, cents(i.value)]));
  try { await post("/api/settings", { prices, shipping: cents($("shipping").value) }); m.className = "msg ok"; m.textContent = "Kaydedildi. Yeni fiyatlar sitede hemen geçerli."; } catch (err) { m.className = "msg"; m.textContent = "Kaydedilemedi: fiyat en az 1 € olmalı."; }
  m.hidden = false;
};
document.querySelectorAll("nav [data-tab]").forEach((b) => { b.onclick = () => (b.dataset.tab === "orders" ? loadOrders() : loadPrices()).catch(() => {}); });
$("out").onclick = async () => { await fetch("/api/login", { method: "DELETE" }); show("login"); };
$("reload").onclick = () => loadOrders().catch(() => {}); $("all").onchange = () => loadOrders().catch(() => {});
loadOrders().catch(() => {});
