/* The design and the checkout of a personalised gift's page (scripts/partners.py product_page).
   window.PZ = {code, cc, lang, mode, locale, t: {texts}, base?}. The customer chooses a text or a picture of
   their own; PayPal's button stores the order with that design (functions/api/shop) and takes the payment.
   With PZ.base (a blank product: {art, area, colors, sizes}) the design is drawn on our mockup in a canvas:
   colour, size, a movable and scalable picture or text, and the picture's plain background can be removed.
   The order then carries the picture to print, the mockup as the customer saw it and the options. */
(() => {
  const PZ = window.PZ; if (!PZ) return;
  const $ = (id) => document.getElementById(id); const T = PZ.t; const B = PZ.base || null;
  const state = { mode: PZ.mode === "image" ? "image" : "text", file: null, upload: null, mockup: null,
    color: B ? B.colors[0] : null, tcolor: "#1f1f23", tpicked: false, scale: 0.8, dx: 0, dy: 0, bg: false, tol: 14, img: null, cut: null };
  const msg = (text, ok) => { const m = $("pz-msg"); m.hidden = !text; m.textContent = text || ""; m.classList.toggle("ok", !!ok); if (text) m.scrollIntoView({ block: "nearest", behavior: "smooth" }); };
  const eur = (cents) => new Intl.NumberFormat(PZ.lang === "nl" ? "nl-NL" : "de-DE", { style: "currency", currency: "EUR" }).format(cents / 100);
  const track = (name, p) => { try { if (window.gtag) window.gtag("event", name, Object.assign({ item_id: PZ.code }, p || {})); } catch (e) { /* analytics is optional */ } };
  const text = () => $("pz-text").value.trim();
  const changed = () => { state.upload = null; state.mockup = null; msg(""); preview(); };

  /* ---------- the mockup of a blank product ---------- */
  const cv = B && $("pz-canvas"); const K = cv ? cv.width / 600 : 1; const arts = {};
  const area = () => { const [x, y, w, h] = B.area; return { x: x * K, y: y * K, w: w * K, h: h * K }; };
  const art = (hex) => arts[hex] || (arts[hex] = new Promise((ok, no) => {
    const i = new Image(); i.onload = () => ok(i); i.onerror = no;
    i.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(B.art.split("{color}").join(hex));
  }));
  const dark = (hex) => { const n = parseInt(hex.slice(1), 16); return ((n >> 16) * 299 + ((n >> 8) & 255) * 587 + (n & 255) * 114) / 1000 < 140; };
  const source = () => (state.mode === "image" ? (state.bg && state.cut) || state.img : null);
  const hasDesign = () => (state.mode === "text" ? !!text() : !!state.img);

  async function draw() {
    const c = cv.getContext("2d"); const hex = state.color.hex; const pic = await art(hex);
    if (hex !== state.color.hex) return;                       // the colour changed while its drawing loaded
    c.clearRect(0, 0, cv.width, cv.height); c.drawImage(pic, 0, 0, cv.width, cv.height);
    const a = area(); const cx = a.x + a.w / 2 + state.dx * a.w, cy = a.y + a.h / 2 + state.dy * a.h;
    cv.classList.toggle("has", hasDesign());
    if (!hasDesign()) {                                        // where the design will be
      c.save(); c.setLineDash([10, 8]); c.lineWidth = 3; c.strokeStyle = dark(hex) ? "rgba(255,255,255,.6)" : "rgba(40,20,70,.35)"; c.strokeRect(a.x, a.y, a.w, a.h); c.restore(); return;
    }
    c.save(); c.beginPath(); c.rect(a.x, a.y, a.w, a.h); c.clip();
    const s = source();
    if (s) {
      const f = Math.min(a.w / s.width, a.h / s.height) * state.scale; const w = s.width * f, h = s.height * f;
      c.imageSmoothingQuality = "high"; c.drawImage(s, cx - w / 2, cy - h / 2, w, h);
    } else {
      const lines = text().split("\n").map((l) => l.trim()).filter(Boolean).slice(0, 8); const font = (px) => `700 ${px}px Outfit, Manrope, system-ui, sans-serif`;
      let px = Math.min((a.h * state.scale) / (lines.length * 1.18), a.w * 0.5);
      c.font = font(px); const widest = Math.max(...lines.map((l) => c.measureText(l).width));
      if (widest > a.w * state.scale) px *= (a.w * state.scale) / widest;
      c.font = font(px); c.fillStyle = state.tcolor; c.textAlign = "center"; c.textBaseline = "middle";
      lines.forEach((l, i) => c.fillText(l, cx, cy + (i - (lines.length - 1) / 2) * px * 1.18));
    }
    c.restore();
  }
  /* the plain background of a picture: everything that is joined to the picture's edge and looks like the edge */
  function cutout() {
    const src = state.img; const w = src.width, h = src.height; const out = document.createElement("canvas"); out.width = w; out.height = h;
    const c = out.getContext("2d", { willReadFrequently: true }); c.drawImage(src, 0, 0); const im = c.getImageData(0, 0, w, h); const d = im.data;
    const at = (x, y) => { const i = (y * w + x) * 4; return [d[i], d[i + 1], d[i + 2]]; };
    const refs = [[0, 0], [w - 1, 0], [0, h - 1], [w - 1, h - 1], [w >> 1, 0], [w >> 1, h - 1], [0, h >> 1], [w - 1, h >> 1]].map(([x, y]) => at(x, y));
    const thr = Math.pow((state.tol / 100) * 441, 2); const seen = new Uint8Array(w * h); const stack = new Int32Array(w * h); let n = 0;
    const isBg = (p) => { const i = p * 4; if (d[i + 3] < 12) return true; for (const r of refs) { const a = d[i] - r[0], b = d[i + 1] - r[1], g = d[i + 2] - r[2]; if (a * a + b * b + g * g <= thr) return true; } return false; };
    const push = (p) => { if (!seen[p]) { seen[p] = 1; if (isBg(p)) stack[n++] = p; } };
    for (let x = 0; x < w; x++) { push(x); push((h - 1) * w + x); } for (let y = 0; y < h; y++) { push(y * w); push(y * w + w - 1); }
    const gone = new Uint8Array(w * h);
    while (n) { const p = stack[--n]; gone[p] = 1; const x = p % w; if (x) push(p - 1); if (x < w - 1) push(p + 1); if (p >= w) push(p - w); if (p < w * (h - 1)) push(p + w); }
    for (let p = 0; p < w * h; p++) {
      if (gone[p]) d[p * 4 + 3] = 0;
      else { const x = p % w; if ((x && gone[p - 1]) || (x < w - 1 && gone[p + 1]) || (p >= w && gone[p - w]) || (p < w * (h - 1) && gone[p + w])) d[p * 4 + 3] = d[p * 4 + 3] >> 1; }   // a softer edge
    }
    c.putImageData(im, 0, 0); state.cut = out;
  }
  function loadPicture(file) {
    return new Promise((ok, no) => {
      const i = new Image(); const url = URL.createObjectURL(file);
      i.onload = () => {
        const f = Math.min(1, 1800 / Math.max(i.naturalWidth, i.naturalHeight)); const c = document.createElement("canvas");
        c.width = Math.max(1, Math.round(i.naturalWidth * f)); c.height = Math.max(1, Math.round(i.naturalHeight * f));
        c.getContext("2d").drawImage(i, 0, 0, c.width, c.height); URL.revokeObjectURL(url); ok(c);
      };
      i.onerror = () => { URL.revokeObjectURL(url); no(new Error("image")); }; i.src = url;
    });
  }
  const blob = (canvas, type, q) => new Promise((ok) => canvas.toBlob(ok, type, q));

  function preview() {
    if (B) { draw().catch(() => {}); return; }
    const box = $("pz-preview-box"); box.textContent = "";
    if (state.mode === "text" && text()) { const s = document.createElement("span"); s.className = "pz-preview-text"; s.textContent = text(); box.appendChild(s); }
    if (state.mode === "image" && state.file) { const i = document.createElement("img"); i.alt = ""; i.src = URL.createObjectURL(state.file); box.appendChild(i); }
    $("pz-preview").hidden = !box.firstChild;
  }
  function setMode(mode) {
    state.mode = mode;
    document.querySelectorAll(".pz-modes button").forEach((b) => { const on = b.dataset.mode === mode; b.classList.toggle("on", on); b.setAttribute("aria-selected", on); });
    document.querySelectorAll(".pz-field[data-for]").forEach((f) => { f.hidden = f.dataset.for !== mode; });
    changed();
  }
  document.querySelectorAll(".pz-modes button").forEach((b) => { b.onclick = () => setMode(b.dataset.mode); });
  $("pz-text").oninput = changed;
  $("pz-file").onchange = async (e) => {
    const f = e.target.files[0]; state.file = null; state.img = null; state.cut = null;
    if (f && (!/^image\/(jpeg|png|webp)$/.test(f.type) || f.size > 6 * 1024 * 1024)) { msg(T.bad_image); e.target.value = ""; }
    else if (f) {
      state.file = f;
      if (B) { try { state.img = await loadPicture(f); if (state.bg) cutout(); } catch (err) { state.file = null; e.target.value = ""; msg(T.bad_image); } }
    }
    $("pz-file-name").textContent = state.file ? `${state.file.name} · ${T.image_change}` : T.image_pick; if (state.file) changed(); else { state.upload = null; state.mockup = null; preview(); }
  };

  if (B) {
    const pick = (box, value) => box.querySelectorAll("button").forEach((b) => b.classList.toggle("on", b.dataset.color === value));
    const setColor = (c) => {
      state.color = c; if ($("pz-colors")) { pick($("pz-colors"), c.id); $("pz-color-name").textContent = c.name; }
      if (!state.tpicked) { state.tcolor = dark(c.hex) ? "#ffffff" : "#1f1f23"; pick($("pz-tcolors"), state.tcolor); }
      changed();
    };
    if ($("pz-colors")) $("pz-colors").onclick = (e) => { const b = e.target.closest("button"); if (b) setColor(B.colors.find((c) => c.id === b.dataset.color)); };
    $("pz-tcolors").onclick = (e) => { const b = e.target.closest("button"); if (b) { state.tcolor = b.dataset.color; state.tpicked = true; pick($("pz-tcolors"), state.tcolor); changed(); } };
    if ($("pz-size")) $("pz-size").onchange = () => msg("");
    $("pz-scale").oninput = (e) => { state.scale = e.target.value / 100; changed(); };
    let wait = 0; const recut = () => { clearTimeout(wait); wait = setTimeout(() => { if (state.img && state.bg) cutout(); changed(); }, 120); };
    $("pz-bg").onchange = (e) => { state.bg = e.target.checked; $("pz-tol-row").hidden = !state.bg; recut(); };
    $("pz-tol").oninput = (e) => { state.tol = +e.target.value; recut(); };
    let grab = null;                                         // drag the design inside its area
    cv.onpointerdown = (e) => { if (!hasDesign()) return; grab = { x: e.clientX, y: e.clientY, dx: state.dx, dy: state.dy }; cv.setPointerCapture(e.pointerId); };
    cv.onpointermove = (e) => {
      if (!grab) return; const r = cv.getBoundingClientRect(); const a = area(); const f = cv.width / r.width; const lim = (v) => Math.max(-0.5, Math.min(0.5, v));
      state.dx = lim(grab.dx + ((e.clientX - grab.x) * f) / a.w); state.dy = lim(grab.dy + ((e.clientY - grab.y) * f) / a.h); state.mockup = null; draw().catch(() => {});
    };
    cv.onpointerup = cv.onpointercancel = () => { grab = null; };
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => preview());
    setColor(state.color);
  }
  setMode(state.mode);
  $("pz-dm").onclick = () => track("partner_contact");

  const valid = () => {
    if (B && $("pz-size") && !$("pz-size").value) { msg(T.need_size); $("pz-size").focus(); return false; }
    if (state.mode === "text" && !text()) { msg(T.need_text); $("pz-text").focus(); return false; }
    if (state.mode === "image" && !state.file) { msg(T.need_image); return false; }
    return true;
  };
  async function put(body, type) {
    const r = await fetch("/api/shop/upload", { method: "POST", headers: { "content-type": type }, body });
    if (!r.ok) throw new Error("upload");
    return (await r.json()).id;
  }
  async function upload() {                                  // the picture to print
    if (state.upload) return state.upload;
    msg(T.uploading, true);
    let body = state.file, type = state.file.type;
    if (B && state.bg && state.cut) {                        // without its background: a PNG, smaller if it is too heavy
      type = "image/png"; body = await blob(state.cut, type);
      if (!body || body.size > 6 * 1024 * 1024) { const c = document.createElement("canvas"); c.width = state.cut.width >> 1; c.height = state.cut.height >> 1; c.getContext("2d").drawImage(state.cut, 0, 0, c.width, c.height); body = await blob(c, type); }
    }
    state.upload = await put(body, type); msg(""); return state.upload;
  }
  async function mockup() {                                  // the product as the customer saw it
    if (!B) return "";
    if (state.mockup) return state.mockup;
    msg(T.making, true); await draw();
    state.mockup = await put(await blob(cv, "image/jpeg", 0.9), "image/jpeg"); msg(""); return state.mockup;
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
            if (B) { body.mockup = await mockup(); body.opts = { color: state.color.name, size: $("pz-size") ? $("pz-size").value : "", text_color: state.mode === "text" ? state.tcolor : "", background_removed: state.mode === "image" && state.bg }; }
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
  window.PZ.test = { state, valid, upload, mockup };          // for checks in the browser console
})();
