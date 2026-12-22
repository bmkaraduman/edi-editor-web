/* Static provider: ranks in the browser from data.json + items-<CC>.json (built by scripts/export_static.py).
   Same house rules as the server: pictures verified at build time, one listing per product /
   family / near-duplicate cluster, giftability floor and damping, a per-shop cap per block. */
(function () {
  const W = { gender: 0.9, age: 0.6, occasion: 0.8, personality: 1.0 };
  const GIFT_FLOOR = 0.15, HOME_FLOOR = 0.5, MERCHANT_CAP = 4, BLOCK = 12;
  const norm = (s) => (s || "").replace(/ı/g, "i").replace(/İ/g, "i").replace(/ß/g, "ss").normalize("NFKD").replace(/[̀-ͯ]/g, "").toLowerCase().replace(/[^a-z0-9 ]+/g, " ").replace(/\s+/g, " ").trim();
  const NEAR_STEM = 0.5, NEAR_DESC = 0.9;
  let DATA = null, index = null; const ITEMS = {};
  /* variant stem: title cut at the first separator, size/colour/volume tokens removed (mirrors app/ml/search.py) */
  const VARIANT_TOKEN = /^(\d+([.,]\d+)?(ml|cl|l|g|kg|mm|cm|m|w|v|a|er|x|st|stk|pcs|pack|paar|pair)?|x?s|m|l|xl|xxl|xxxl|\d+-\d+|\d+\/\d+|gr(o|ö)(ss|ß)e|size|farbe|colou?r|black|white|schwarz|weiss|blau|blue|rot|red|grau|grey|gray|beige|braun|brown|grun|green|gelb|yellow|rosa|pink|navy|marine|oliv|olive|silber|silver|gold)$/;
  const stemTokens = (t) => norm(t.split(/\s+[–|\-\/]\s+|\s*\|\s*|,\s+/)[0]).split(" ").filter((x) => x && !VARIANT_TOKEN.test(x));
  const trigrams = (s) => { const g = new Set(); const p = ` ${s} `; for (let i = 0; i < p.length - 2; i++) g.add(p.slice(i, i + 3)); return g; };
  const setCos = (a, b) => { let n = 0; a.forEach((x) => { if (b.has(x)) n++; }); return n / Math.sqrt(a.size * b.size || 1); };
  function prepare(it) {
    const toks = stemTokens(it.t);
    it.k = it.cid ? ["concept:" + it.cid] : [`${it.mid}:${toks.slice(0, 3).join(" ")}`, `fam:${it.mid}:${toks.slice(0, 2).join(" ")}`];
    if (!it.cid && toks.length >= 3) it.k.push("same:" + toks.join(" "));   /* one article from two shops */
    if (it.i) it.k.push("img:" + it.i);
    it.tg = trigrams(toks.join(" ")); it.dw = new Set(norm(it.d).split(" ").filter((x) => x.length > 2));
    it.n = [norm(it.t), norm(it.t), norm((it.kw || []).join(" ")), norm(it.d), norm(it.b || ""), norm(it.cat || ""), norm(it.pt2 || "")].join(" ");
  }
  const ready = fetch("/data.json").then((r) => r.json()).then((d) => { DATA = d; return d; });
  /* each country's products live in their own file and load on first use */
  const items = (cc) => ITEMS[cc] || (ITEMS[cc] = fetch(`/items-${cc}.json`).then((r) => r.json()).then((rows) => { rows.forEach(prepare); return rows; }));
  let where = null;
  async function countryOf(id) {
    where = where || fetch("/where.json").then((r) => r.json());
    const w = await where;
    return Object.keys(w).find((cc) => { for (let i = w[cc].indexOf(id); i >= 0; i = w[cc].indexOf(id, i + 1)) if (i % 16 === 0) return true; return false; });
  }
  const nearDuplicate = (it, shown) => shown.some((o) => setCos(it.tg, o.tg) >= NEAR_STEM || setCos(it.dw, o.dw) >= NEAR_DESC);
  /* tokens plus a 5-letter prefix per long token, so "weihnachten" meets "Weihnachts-Flaschentüte" and "geschenk" meets "Geschenkset" */
  const toks = (text) => { const out = []; text.split(" ").forEach((t) => { if (t.length > 1) { out.push(t); if (t.length > 5) out.push(t.slice(0, 5) + "~"); } }); return out; };
  function buildIndex(cc, docs) {
    const df = new Map(); const tfs = docs.map((it) => { const m = new Map(); toks(it.n).forEach((t) => m.set(t, (m.get(t) || 0) + 1)); m.forEach((_, t) => df.set(t, (df.get(t) || 0) + 1)); return m; });
    const N = docs.length; const idf = (t) => Math.log((N + 1) / ((df.get(t) || 0) + 1)) + 1;
    const vecs = tfs.map((m) => { const v = new Map(); let n = 0; m.forEach((c, t) => { const w = (1 + Math.log(c)) * idf(t); v.set(t, w); n += w * w; }); n = Math.sqrt(n) || 1; v.forEach((w, t) => v.set(t, w / n)); return v; });
    index = { cc, docs, vecs, idf };
  }
  function queryVec(text) { const m = new Map(); toks(norm(text)).forEach((t) => m.set(t, (m.get(t) || 0) + 1)); const v = new Map(); let n = 0; m.forEach((c, t) => { const w = (1 + Math.log(c)) * index.idf(t); v.set(t, w); n += w * w; }); n = Math.sqrt(n) || 1; v.forEach((w, t) => v.set(t, w / n)); return v; }
  const cos = (a, b) => { let s = 0; a.forEach((w, t) => { const x = b.get(t); if (x) s += w * x; }); return s; };
  function expand(labels, lang) { const out = []; labels.forEach((l) => { const by = DATA.lexicon[l] || {}; out.push(...(by[lang] || []).slice(0, 6)); if (lang !== "en") out.push(...(by.en || []).slice(0, 6)); }); return out.join(" "); }
  const keysOf = (it) => it.k;
  /* one listing per product / family / near-duplicate (checked against what the page shows, for the
     first `need` picks), plus at most MERCHANT_CAP per shop per block (surplus moves down) */
  function pick(rows, exclude = [], need = 60, cap = MERCHANT_CAP) {
    const seen = new Set(exclude); const out = [], deferred = []; const per = {}, shown = {};
    rows.forEach((r) => {
      const ks = keysOf(r.it); if (ks.some((k) => seen.has(k))) return;
      if (out.length < need && nearDuplicate(r.it, shown[r.it.mid] || [])) return;
      ks.forEach((k) => seen.add(k));
      const key = r.it.mid + ":" + Math.floor(out.length / BLOCK);
      if ((per[key] || 0) >= cap) { deferred.push(r); return; }
      per[key] = (per[key] || 0) + 1; out.push(r); (shown[r.it.mid] = shown[r.it.mid] || []).push(r.it);
    });
    return out.concat(deferred);
  }
  /* neighbours differ (mirrors spread() in app/ml/search.py): the next card is the best-ranked of the
     next SPREAD rows whose category is not among the last two shown and whose shop and title stem
     differ from the last one; failing that another category than the last; failing that the best-ranked */
  const SPREAD = 24;
  const kind = (it) => [(it.lab && it.lab.category && it.lab.category[0]) || "-" + it.id, it.mid, norm(it.t).split(" ").slice(0, 2).join(" ")];
  function spread(rows) {
    const pool = rows.slice(), out = [], last = [];
    while (pool.length) {
      const ahead = pool.slice(0, SPREAD).map((r) => kind(r.it)), cats = last.slice(-2).map((k) => k[0]), prev = last[last.length - 1];
      const block = last.slice(last.length - (last.length % BLOCK)), n = {};       // the shop cap of a block still holds
      block.forEach((k) => { n[k[1]] = (n[k[1]] || 0) + 1; });
      let ok = ahead.map((k, i) => i).filter((i) => (n[ahead[i][1]] || 0) < MERCHANT_CAP);
      if (!ok.length) ok = ahead.map((k, i) => i);
      let j = ok.find((i) => !cats.includes(ahead[i][0]) && (!prev || (ahead[i][1] !== prev[1] && ahead[i][2] !== prev[2])));
      if (j === undefined) j = prev ? ok.find((i) => ahead[i][0] !== prev[0]) : ok[0];
      if (j === undefined) j = ok[0];
      last.push(ahead[j]); out.push(pool.splice(j, 1)[0]);
    }
    return out;
  }
  function rank(p, docs) {
    if (!index || index.cc !== p.country) buildIndex(p.country, docs);
    const lang = DATA.countries[p.country].lang;
    const chosen = [...(p.gender && p.gender !== "unisex" ? [p.gender] : []), ...p.age, ...p.occasion, ...p.personality];
    const typed = norm(p.q || "");
    const qv = chosen.length || typed ? queryVec(`${typed} ${typed} ${chosen.length ? expand(chosen, lang) : ""}`) : null;
    const facets = [["age", p.age], ["occasion", p.occasion], ["personality", p.personality]];
    const out = []; const cats = p.category || [];
    index.docs.forEach((it, i) => {
      if (p.price_min != null && it.p < p.price_min) return; if (p.price_max != null && it.p > p.price_max) return;
      const g = (l) => it.s[l] || 0;
      /* category is a hard filter; picking one also lifts the gift floor (a 3-seater sofa under Furniture) */
      if (cats.length && !cats.some((c) => g(c) >= 0.5)) return;
      if (!typed && !cats.length && it.g < GIFT_FLOOR) return;
      /* only campaign products (app/deals.py); on its own: the clearly gift-like ones */
      if (p.deal && (!it.dl || (!chosen.length && !typed && !cats.length && it.g < HOME_FLOOR))) return;
      let s = 0; const why = []; const parts = [];
      if (qv) s += cos(qv, index.vecs[i]) * (typed ? 2 : 1);
      if (p.gender === "female" || p.gender === "male") { const o = p.gender === "female" ? "male" : "female"; const v = Math.max(g(p.gender), 0.7 * g("unisex")); s += W.gender * (v - 0.8 * g(o)); parts.push(v); if (g(p.gender) >= 0.5) why.push(p.gender); }
      facets.forEach(([f, ls]) => { if (!ls.length) return; let best = 0; ls.forEach((l) => { best = Math.max(best, g(l)); if (g(l) >= 0.5) why.push(l); }); s += W[f] * best; parts.push(best); });
      if (cats.length) why.unshift(cats.reduce((a, c) => (g(c) > g(a) ? c : a), cats[0]));
      if (cats.length && !chosen.length && !typed) s = Math.max(...cats.map(g)) * (0.3 + 0.7 * it.g) + 0.15 * ((((i + 1) * 2654435761) % 1000) / 1000);
      else if (!chosen.length && !typed) s = (((i + 1) * 2654435761) % 1000) / 1000 * (it.g >= HOME_FLOOR ? it.g : 0); else s *= 0.3 + 0.7 * it.g;
      const match = parts.length ? Math.round(100 * parts.reduce((a, b) => a + b, 0) / parts.length) : null;
      out.push({ it, s, why: [...new Set(why)].slice(0, 4), match });
    });
    if (p.sort === "price_asc") out.sort((a, b) => a.it.p - b.it.p || b.s - a.s);
    else if (p.sort === "price_desc") out.sort((a, b) => b.it.p - a.it.p || b.s - a.s);
    else out.sort((a, b) => b.s - a.s);
    const need = (p.offset || 0) + (p.limit || 36) + BLOCK, picked = pick(out, [], need);
    return p.sort && p.sort !== "relevance" ? picked : spread(picked.slice(0, need)).concat(picked.slice(need));
  }
  const lab = (l, lang) => (DATA.labels[l] || {})[lang] || l;
  /* dist/pdata/<first 3 id characters>.json: our texts of the products that have them (scripts/product_texts.py) */
  const shards = {};
  const ownTexts = async (id) => {
    const key = id.slice(0, 3);
    if (!(key in shards)) shards[key] = fetch(`/pdata/${key}.json`).then((r) => (r.ok ? r.json() : {})).catch(() => ({}));
    return (await shards[key])[id] || null;
  };
  const render = (it, lang, why = [], match = null) => ({ id: it.id, title: it.on || it.t, description: it.d, price: it.p, price_text: it.pt, rrp_text: it.rt || null, deal: it.dl || null, merchant: it.m, brand: it.b || "", emoji: it.e, image: it.i || "", gallery: it.i ? 1 + (it.imgs || []).length : 0, why: why.map((w) => lab(w, lang)), match, link: it.u, detail: `/p/${it.id}/` });
  /* which partner products fit a search: the chosen category, every facet with a choice, and the typed words; none among the campaign products */
  const partnersFor = (p) => {
    const cats = p.category || []; const words = norm(p.q || "").split(" ").filter((w) => w.length > 3);
    if (p.deal || p.price_max != null) return [];
    return ((DATA.partners || {})[p.country] || []).filter((c) => {
      if (cats.length && !cats.some((x) => c.cat.includes(x))) return false;
      if ([p.age, p.occasion, p.personality].some((ls) => ls && ls.length && !ls.some((l) => c.labels.includes(l)))) return false;
      const text = norm(c.kw); return !words.length || words.some((w) => text.includes(w));
    }).slice(0, 4);
  };
  window.GF = {
    countries: async () => (await ready).countries,
    options: async (lang) => { await ready; return { facets: Object.fromEntries(Object.entries(DATA.facets).map(([f, ls]) => [f, ls.map((l) => ({ id: l, label: lab(l, lang) }))])), titles: Object.fromEntries(Object.entries(DATA.titles).map(([f, v]) => [f, v[lang]])), clashes: DATA.clashes || [] }; },
    stats: async () => { await ready; return { products: Object.values(DATA.counts).reduce((a, b) => a + b, 0), model: DATA.report }; },
    search: async (p) => {
      await ready; const lang = DATA.countries[p.country].lang; const all = rank(p, await items(p.country));
      const results = all.slice(p.offset, p.offset + p.limit).map((r) => render(r.it, lang, r.why, r.match));
      /* a partner shop's handmade products (scripts/partners.py; DE, NL, BE) lead the first page of every search they fit */
      const top = p.offset ? [] : partnersFor(p).map((c) => Object.assign({ partner: true, why: [], match: null, price: null, detail: c.link, gallery: 1, emoji: "" }, c));
      return { total: all.length + top.length, demo: !DATA.real.includes(p.country), results: top.concat(results) };
    },
    upcoming: async (cc) => {
      await ready; const u = DATA.upcoming[cc]; if (!u) return null; const lang = DATA.countries[cc].lang;
      const all = rank({ country: cc, age: [], occasion: [u.occasion], personality: [], sort: "relevance" }, await items(cc));
      return Object.assign({}, u, { total: all.length, results: all.slice(0, 16).map((r) => render(r.it, lang, r.why, r.match)) });
    },
    product: async (id) => {
      await ready; const cc = await countryOf(id); if (!cc) return null;
      const docs = await items(cc); const it = docs.find((x) => x.id === id); if (!it) return null;
      const lang = DATA.countries[it.c].lang; const d = render(it, lang);
      const own = (await ownTexts(id)) || {};   /* our description and "why it makes a good gift": dist/pdata, not items-<CC>.json */
      Object.assign(d, { own: own.d || "", why_gift: own.w || "", why_title: (DATA.why || {})[lang] || (DATA.why || {}).en || "", country: it.c, lang, images: it.i ? [it.i, ...(it.imgs || [])] : [], category: it.cat || "", product_type: "", keywords: it.kw || [], details: it.det || {}, rules: it.r || [], source: it.src || "feed",
        labels: Object.fromEntries(Object.entries(it.lab || {}).filter(([f, ls]) => ls.length && !(f === "gender" && ls[0] === "unisex")).map(([f, ls]) => [f, ls.map((l) => ({ id: l, label: lab(l, lang) }))])) });
      if (!index || index.cc !== it.c) buildIndex(it.c, docs);
      const qv = queryVec([it.t, (it.kw || []).join(" "), it.cat || ""].join(" "));
      const rows = index.docs.map((x, i) => ({ it: x, s: cos(qv, index.vecs[i]) * (0.3 + 0.7 * x.g) })).filter((r) => r.it.id !== it.id).sort((a, b) => b.s - a.s);
      d.similar = pick(rows, keysOf(it), 8 + BLOCK, Infinity).filter((r) => !nearDuplicate(r.it, [it])).slice(0, 8).map((r) => render(r.it, lang));
      return d;
    },
  };
})();
