/* The design and the checkout of a personalised gift's page (scripts/partners.py product_page).
   window.PZ = {code, cc, lang, mode, locale, t: {texts}}. The customer chooses a text or a picture of their
   own; PayPal's button stores the order with that design (functions/api/shop) and takes the payment. */
(() => {
  const PZ = window.PZ; if (!PZ) return;
  const $ = (id) => document.getElementById(id); const T = PZ.t;
  const state = { mode: PZ.mode === "image" ? "image" : "text", file: null, upload: null };
  const msg = (text, ok) => { const m = $("pz-msg"); m.hidden = !text; m.textContent = text || ""; m.classList.toggle("ok", !!ok); if (text) m.scrollIntoView({ block: "nearest", behavior: "smooth" }); };
  const eur = (cents) => new Intl.NumberFormat(PZ.lang === "nl" ? "nl-NL" : "de-DE", { style: "currency", currency: "EUR" }).format(cents / 100);
  const track = (name, p) => { try { if (window.gtag) window.gtag("event", name, Object.assign({ item_id: PZ.code }, p || {})); } catch (e) { /* analytics is optional */ } };

  function preview() {
    const box = $("pz-preview-box"); const text = $("pz-text").value.trim(); box.textContent = "";
    if (state.mode === "text" && text) { const s = document.createElement("span"); s.className = "pz-preview-text"; s.textContent = text; box.appendChild(s); }
    if (state.mode === "image" && state.file) { const i = document.createElement("img"); i.alt = ""; i.src = URL.createObjectURL(state.file); box.appendChild(i); }
    $("pz-preview").hidden = !box.firstChild;
  }
  function setMode(mode) {
    state.mode = mode;
    document.querySelectorAll(".pz-modes button").forEach((b) => { const on = b.dataset.mode === mode; b.classList.toggle("on", on); b.setAttribute("aria-selected", on); });
    document.querySelectorAll(".pz-field[data-for]").forEach((f) => { f.hidden = f.dataset.for !== mode; });
    msg(""); preview();
  }
  document.querySelectorAll(".pz-modes button").forEach((b) => { b.onclick = () => setMode(b.dataset.mode); });
  $("pz-text").oninput = () => { msg(""); preview(); };
  $("pz-file").onchange = (e) => {
    const f = e.target.files[0]; state.upload = null; state.file = null;
    if (f && (!/^image\/(jpeg|png|webp)$/.test(f.type) || f.size > 6 * 1024 * 1024)) { msg(T.bad_image); e.target.value = ""; }
    else if (f) { state.file = f; msg(""); }
    $("pz-file-name").textContent = state.file ? `${state.file.name} · ${T.image_change}` : T.image_pick; preview();
  };
  setMode(state.mode);
  $("pz-dm").onclick = () => track("partner_contact");

  const valid = () => {
    if (state.mode === "text" && !$("pz-text").value.trim()) { msg(T.need_text); $("pz-text").focus(); return false; }
    if (state.mode === "image" && !state.file) { msg(T.need_image); return false; }
    return true;
  };
  async function upload() {
    if (state.upload) return state.upload;
    msg(T.uploading, true);
    const r = await fetch("/api/shop/upload", { method: "POST", headers: { "content-type": state.file.type }, body: state.file });
    if (!r.ok) throw new Error("upload");
    state.upload = (await r.json()).id; msg(""); return state.upload;
  }
  function done(id) {
    $("pz-design").hidden = true; document.querySelector(".pz-buy").hidden = true;
    const m = $("pz-msg"); m.hidden = false; m.className = "pz-msg done"; m.textContent = "";
    const b = document.createElement("b"); b.textContent = T.thanks; const s = document.createElement("span"); s.textContent = T.thanks_sub.replace("{id}", id);
    m.append(b, s); m.scrollIntoView({ block: "center", behavior: "smooth" });
  }

  fetch("/api/shop/config").then((r) => (r.ok ? r.json() : null)).catch(() => null).then((cfg) => {
    if (!cfg || cfg.prices[PZ.code] == null) return;
    const price = cfg.prices[PZ.code];
    $("pz-amount").textContent = eur(price); $("pz-ship").textContent = cfg.shipping ? T.price_ship.replace("{p}", eur(cfg.shipping)) : T.price_free; $("pz-price").hidden = false;
    if (!cfg.paypal) { $("pz-soon").hidden = false; return; }
    const sdk = document.createElement("script");
    sdk.src = `https://www.paypal.com/sdk/js?client-id=${encodeURIComponent(cfg.paypal)}&currency=EUR&intent=capture&components=buttons&locale=${PZ.locale}`;
    sdk.onload = () => {
      $("pz-or").hidden = false; $("pz-paypal").hidden = false;
      window.paypal.Buttons({
        style: { layout: "vertical", shape: "pill", label: "buynow", height: 48 },
        onClick: (data, actions) => (valid() ? actions.resolve() : actions.reject()),
        createOrder: async () => {
          try {
            const body = { code: PZ.code, cc: PZ.cc, lang: PZ.lang, mode: state.mode, text: $("pz-text").value, note: $("pz-note").value, upload: state.mode === "image" ? await upload() : "" };
            const r = await fetch("/api/shop/order", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(body) });
            if (!r.ok) throw new Error("order");
            track("begin_checkout", { value: (price + cfg.shipping) / 100, currency: "EUR" });
            return (await r.json()).paypal;
          } catch (e) { msg(e.message === "upload" ? T.bad_image : T.failed); throw e; }
        },
        onShippingAddressChange: (data, actions) => {
          const cc = data.shippingAddress && data.shippingAddress.countryCode;
          if (cc && !cfg.ship_to.includes(cc)) { msg(T.bad_country); return actions.reject(data.errors && data.errors.COUNTRY_ERROR); }
        },
        onApprove: async (data) => {
          const r = await fetch("/api/shop/capture", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ paypal: data.orderID }) });
          const out = r.ok ? await r.json() : null;
          if (out && out.status === "paid") { track("purchase", { transaction_id: out.id, value: (price + cfg.shipping) / 100, currency: "EUR" }); done(out.id); } else msg(T.failed);
        },
        onError: () => msg(T.failed),
      }).render("#pz-paypal-buttons");
    };
    document.head.appendChild(sdk);
  });
})();
