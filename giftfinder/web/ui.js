/* giftdetect.com UI: the search bar of comboboxes is the search engine; /p/{id} is the product page. Expects a provider on window.GF:
   GF.countries() -> {CC:{name,lang,currency,flag}}
   GF.options(lang) -> {facets:{facet:[{id,label}]}, titles:{facet:text}}
   GF.search(params) -> {total, demo, results:[...]}  params: country, q, gender, age[], occasion[], personality[], price_min, price_max, sort, limit, offset
   GF.product(id) -> {...card fields, images[], brand, category, keywords[], details{}, labels{facet:[{id,label}]}, similar[]}
   GF.stats() -> {products, model} */
const I18N = {
  en: { deal: "Deals", dealTitle: "Only gifts on offer", dealSub: "Reduced prices and voucher codes from the shops' current campaigns.", dealCode: "Voucher", adv: "Advanced search", advTitle: "Search within a category", advSub: "Only gifts from the categories you pick are shown. Leave empty to search everything.", clear: "Clear", hero: "What are you looking for a gift for?", sub: "Choose who it is for, the occasion and their personality. The text-mining engine reads product descriptions from local shops and ranks what fits.", any: "Any", budget: "Budget", go: "Find gifts", sort: "Sort", relevance: "Best match", price_asc: "Price: low to high", price_desc: "Price: high to low", title: "Gift ideas", found: "{n} products", view: "View", empty: "Nothing matches this search. Try another budget or fewer criteria.", more: "Show more products", match: "{n}% match", pick: "Pick up to 3", over: "{a} and up", upto: "up to {b}", disclosure: "Links on this site are affiliate links: if you buy something we may earn a small commission at no extra cost to you. Prices and availability are those of the shop at the time of your visit.", demo: "<b>Demo catalog.</b> Example listings until the shop feeds are connected; links open the shop's search page for the product.", back: "← Back to the gift search", shop: "Open at {shop} →", similar: "Similar gift ideas", fits: "A fit for", details: "Details", keywords: "Keywords", brand: "Brand", category: "Category", was: "was {p}", pictures: "{n} pictures", colour: "Colour", condition: "Condition", model: "Model", dimensions: "Dimensions", specifications: "Material / specs", delivery_cost: "Delivery", promotion: "Offer", notfound: "This product is no longer in the catalog.", gender: "For", age: "Age", occasion: "Occasion", personality: "Personality", loading: "Loading…", up_title: "Gifts for {occ}", up_days: "{occ} is in {n} days ({date})", up_today: "{occ} is today!", up_all: "All gifts for {occ} →", settings: "Settings", country: "Country", cookies: "Cookie settings", done: "Done" },
  de: { deal: "Angebote", dealTitle: "Nur Geschenke im Angebot", dealSub: "Reduzierte Preise und Gutscheincodes aus den aktuellen Aktionen der Shops.", dealCode: "Gutschein", adv: "Erweiterte Suche", advTitle: "In einer Kategorie suchen", advSub: "Es werden nur Geschenke aus den gewählten Kategorien gezeigt. Leer lassen, um überall zu suchen.", clear: "Löschen", hero: "Für wen suchst du ein Geschenk?", sub: "Wähle, für wen es ist, den Anlass und die Persönlichkeit. Die Text-Mining-Engine liest Produktbeschreibungen deutscher Shops und sortiert, was passt.", any: "Egal", budget: "Budget", go: "Geschenke finden", sort: "Sortieren", relevance: "Beste Treffer", price_asc: "Preis: aufsteigend", price_desc: "Preis: absteigend", title: "Geschenkideen", found: "{n} Produkte", view: "Ansehen", empty: "Nichts passt zu dieser Suche. Probiere ein anderes Budget oder weniger Kriterien.", more: "Mehr Produkte anzeigen", match: "{n}% passend", pick: "Bis zu 3 wählen", over: "ab {a}", upto: "bis {b}", disclosure: "Links auf dieser Seite sind Affiliate-Links: Wenn du etwas kaufst, erhalten wir eine kleine Provision ohne Mehrkosten für dich. Preise und Verfügbarkeit entsprechen dem Shop zum Zeitpunkt deines Besuchs.", demo: "<b>Demo-Katalog.</b> Beispiel-Listings, bis die Shop-Feeds angebunden sind; Links öffnen die Suchseite des Shops.", back: "← Zurück zur Geschenksuche", shop: "Bei {shop} ansehen →", similar: "Ähnliche Geschenkideen", fits: "Passt für", details: "Details", keywords: "Stichwörter", brand: "Marke", category: "Kategorie", was: "statt {p}", pictures: "{n} Bilder", colour: "Farbe", condition: "Zustand", model: "Modell", dimensions: "Maße", specifications: "Material / Daten", delivery_cost: "Versand", promotion: "Aktion", notfound: "Dieses Produkt ist nicht mehr im Katalog.", gender: "Für", age: "Alter", occasion: "Anlass", personality: "Persönlichkeit", loading: "Lädt…", up_title: "Geschenke zu {occ}", up_days: "{occ} ist in {n} Tagen ({date})", up_today: "{occ} ist heute!", up_all: "Alle Geschenke zu {occ} →", settings: "Einstellungen", country: "Land", cookies: "Cookie-Einstellungen", done: "Fertig" },
  tr: { deal: "Kampanyalar", dealTitle: "Yalnızca kampanyalı hediyeler", dealSub: "Mağazaların güncel kampanyalarından indirimli fiyatlar ve kupon kodları.", dealCode: "Kupon", adv: "Gelişmiş arama", advTitle: "Kategoride ara", advSub: "Yalnızca seçtiğin kategorilerdeki hediyeler gösterilir. Boş bırakırsan tüm ürünlerde aranır.", clear: "Temizle", hero: "Kime hediye arıyorsun?", sub: "Kimin için olduğunu, özel günü ve karakterini seç. Text-mining motoru Türkiye'deki mağazaların ürün açıklamalarını okuyup uygun olanları sıralar.", any: "Fark etmez", budget: "Bütçe", go: "Hediye bul", sort: "Sırala", relevance: "En uygun", price_asc: "Fiyat: artan", price_desc: "Fiyat: azalan", title: "Hediye önerileri", found: "{n} ürün", view: "İncele", empty: "Bu aramaya uyan ürün yok. Başka bir bütçe dene veya kriter azalt.", more: "Daha fazla ürün göster", match: "%{n} uyum", pick: "En fazla 3 seç", over: "{a} ve üzeri", upto: "{b}'ye kadar", disclosure: "Bu sitedeki bağlantılar affiliate (ortaklık) bağlantılarıdır: bir ürün satın alırsanız size ek maliyet olmadan küçük bir komisyon kazanabiliriz. Fiyat ve stok bilgisi ziyaret anındaki mağaza bilgisidir.", demo: "<b>Demo katalog.</b> Mağaza feed'leri bağlanana kadar örnek ürünler gösterilir; bağlantılar mağazanın ürün arama sayfasını açar.", back: "← Hediye aramasına dön", shop: "{shop}'da gör →", similar: "Benzer hediye fikirleri", fits: "Kime uygun", details: "Detaylar", keywords: "Anahtar kelimeler", brand: "Marka", category: "Kategori", was: "eski fiyat {p}", pictures: "{n} görsel", colour: "Renk", condition: "Durum", model: "Model", dimensions: "Ölçüler", specifications: "Malzeme / özellikler", delivery_cost: "Kargo", promotion: "Kampanya", notfound: "Bu ürün artık katalogda değil.", gender: "Kime", age: "Yaş", occasion: "Özel gün", personality: "Karakter", loading: "Yükleniyor…", up_title: "{occ} hediyeleri", up_days: "{occ} {n} gün sonra ({date})", up_today: "{occ} bugün!", up_all: "Tüm {occ} hediyeleri →", settings: "Ayarlar", country: "Ülke", cookies: "Çerez ayarları", done: "Tamam" },
  nl: { deal: "Aanbiedingen", dealTitle: "Alleen cadeaus in de aanbieding", dealSub: "Verlaagde prijzen en kortingscodes uit de lopende acties van de winkels.", dealCode: "Kortingscode", adv: "Uitgebreid zoeken", advTitle: "Zoek binnen een categorie", advSub: "Alleen cadeaus uit de gekozen categorieën worden getoond. Laat leeg om overal te zoeken.", clear: "Wissen", hero: "Voor wie zoek je een cadeau?", sub: "Kies voor wie het is, de gelegenheid en de persoonlijkheid. De text-mining engine leest productbeschrijvingen van Nederlandse winkels en zet wat past bovenaan.", any: "Maakt niet uit", budget: "Budget", go: "Cadeaus zoeken", sort: "Sorteren", relevance: "Beste match", price_asc: "Prijs: laag naar hoog", price_desc: "Prijs: hoog naar laag", title: "Cadeau-ideeën", found: "{n} producten", view: "Bekijk", empty: "Niets past bij deze zoekopdracht. Probeer een ander budget of minder criteria.", more: "Meer producten tonen", match: "{n}% match", pick: "Kies er maximaal 3", over: "{a} en meer", upto: "tot {b}", disclosure: "Links op deze site zijn affiliate links: koop je iets, dan ontvangen wij mogelijk een kleine commissie zonder extra kosten voor jou. Prijzen en voorraad zijn die van de winkel op het moment van je bezoek.", demo: "<b>Demo-catalogus.</b> Voorbeeldproducten totdat de winkelfeeds zijn gekoppeld; links openen de zoekpagina van de winkel.", back: "← Terug naar de cadeauzoeker", shop: "Bekijk bij {shop} →", similar: "Vergelijkbare cadeau-ideeën", fits: "Past bij", details: "Details", keywords: "Trefwoorden", brand: "Merk", category: "Categorie", was: "was {p}", pictures: "{n} foto's", colour: "Kleur", condition: "Staat", model: "Model", dimensions: "Afmetingen", specifications: "Materiaal / specificaties", delivery_cost: "Verzending", promotion: "Actie", notfound: "Dit product staat niet meer in de catalogus.", gender: "Voor", age: "Leeftijd", occasion: "Gelegenheid", personality: "Persoonlijkheid", loading: "Laden…", up_title: "Cadeaus voor {occ}", up_days: "{occ} is over {n} dagen ({date})", up_today: "{occ} is vandaag!", up_all: "Alle cadeaus voor {occ} →", settings: "Instellingen", country: "Land", cookies: "Cookie-instellingen", done: "Klaar" },
  fr: { deal: "Promos", dealTitle: "Uniquement les cadeaux en promotion", dealSub: "Prix réduits et codes promo des offres en cours des boutiques.", dealCode: "Code promo", adv: "Recherche avancée", advTitle: "Chercher dans une catégorie", advSub: "Seuls les cadeaux des catégories choisies sont affichés. Laissez vide pour chercher partout.", clear: "Effacer", hero: "Pour qui cherchez-vous un cadeau ?", sub: "Choisissez pour qui, l'occasion et la personnalité. Le moteur de text mining lit les descriptions de produits de boutiques françaises et classe ce qui convient.", any: "Peu importe", budget: "Budget", go: "Trouver des cadeaux", sort: "Trier", relevance: "Pertinence", price_asc: "Prix croissant", price_desc: "Prix décroissant", title: "Idées cadeaux", found: "{n} produits", view: "Voir", empty: "Rien ne correspond à cette recherche. Essayez un autre budget ou moins de critères.", more: "Voir plus de produits", match: "{n} % compatible", pick: "Choisissez-en 3 maximum", over: "{a} et plus", upto: "jusqu'à {b}", disclosure: "Les liens de ce site sont des liens affiliés : si vous achetez, nous pouvons toucher une petite commission sans surcoût pour vous. Prix et disponibilité sont ceux de la boutique au moment de votre visite.", demo: "<b>Catalogue de démonstration.</b> Fiches exemples en attendant les flux des boutiques ; les liens ouvrent la page de recherche de la boutique.", back: "← Retour à la recherche de cadeaux", shop: "Voir chez {shop} →", similar: "Idées cadeaux similaires", fits: "Convient pour", details: "Détails", keywords: "Mots-clés", brand: "Marque", category: "Catégorie", was: "au lieu de {p}", pictures: "{n} photos", colour: "Couleur", condition: "État", model: "Modèle", dimensions: "Dimensions", specifications: "Matière / caractéristiques", delivery_cost: "Livraison", promotion: "Offre", notfound: "Ce produit n'est plus dans le catalogue.", gender: "Pour", age: "Âge", occasion: "Occasion", personality: "Personnalité", loading: "Chargement…", up_title: "Cadeaux pour {occ}", up_days: "{occ} : dans {n} jours ({date})", up_today: "{occ}, c'est aujourd'hui !", up_all: "Tous les cadeaux pour {occ} →", settings: "Paramètres", country: "Pays", cookies: "Paramètres des cookies", done: "OK" },
};
Object.assign(I18N, window.I18N_EXTRA || {});      // languages added from app/i18n/*.json
const BUDGETS = { USD: [25, 50, 100, 200], EUR: [25, 50, 100, 200], TRY: [500, 1000, 2500, 5000], GBP: [20, 40, 80, 150], CAD: [30, 60, 120, 250], AUD: [30, 70, 150, 300],
  CHF: [25, 50, 100, 200], PLN: [100, 200, 400, 800], SEK: [250, 500, 1000, 2000], DKK: [200, 400, 750, 1500], BRL: [100, 200, 500, 1000], RON: [100, 250, 500, 1000] };
const EXAMPLES = [
  { gender: "female", occasion: "mothers_day", personality: ["wellness"] },
  { gender: "male", occasion: "fathers_day", personality: ["outdoor", "foodie"] },
  { age: "teen", occasion: "birthday", personality: ["gamer"] },
  { occasion: "new_baby" },
  { age: "senior", occasion: "retirement", personality: ["gardener"] },
  { occasion: "valentines", personality: ["homebody"] },
];
const PAGE = 36;
/* Blog pages (/blog/<lang>/...) are this page with an article under the results; window.BLOG = {lang, country}.
   Landing pages reuse it: a country's home page (/de/: {fixed, home, root}) and a gift list
   (/de/geschenke/fuer-papa/: {fixed, root, sel}) open in their own country, and a list starts with
   its search (sel) already run; its products are also in the HTML, for search engines. */
const BLOG = window.BLOG || null;
const BLOG_LANGS = ["en", "de", "nl", "fr", "pl", "it", "es", "sv", "fi", "da", "pt", "ro", "tr"];
const BLOG_WORD = { sv: "Blogg", fi: "Blogi" };
const ON_PRODUCT = !!(BLOG && BLOG.product);             // a product page of its own (it has our own texts)
const BASE = ON_PRODUCT ? BLOG.root : BLOG ? location.pathname : "/", TITLE0 = BLOG && !ON_PRODUCT ? document.title : "giftdetect.com";   // where "back" returns to
if (/^\/p\//.test(location.pathname) && !ON_PRODUCT) { const m = document.createElement("meta"); m.name = "robots"; m.content = "noindex"; document.head.appendChild(m); }   // product pages stay out of the index
let LIST_KEY = null;                                   // a list page's own filters; its heading shows only while they are set
const selKey = () => JSON.stringify([state.sel.gender, state.sel.age, state.sel.occasion, state.sel.personality, state.sel.budget, state.sel.category, !!state.sel.deal]);
function listHead() { const h = document.getElementById("list-head"); if (h) h.hidden = state.view === "product" || LIST_KEY !== selKey(); }
const DETAIL_KEYS = ["colour", "condition", "model", "dimensions", "specifications", "delivery_cost", "promotion"];
const track = (name, params) => { if (window.track) window.track(name, params || {}); };
const pageView = (path, title) => track("page_view", { page_path: path, page_title: title || document.title, page_location: location.origin + path, country: state.country });
const state = { country: null, lang: "en", sel: { gender: "", age: "", occasion: "", personality: [], budget: "", category: [] }, sort: "relevance", offset: 0, total: 0, labels: {}, titles: {}, searched: false, view: "home", product: null };
let COUNTRIES = {};
const $ = (id) => document.getElementById(id);
const esc = (s) => String(s == null ? "" : s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
function t(k, vars = {}) { let s = (I18N[state.lang] || I18N.en)[k] || I18N.en[k] || k; Object.entries(vars).forEach(([a, b]) => { s = s.replace(`{${a}}`, b); }); return s; }
function money(n) { const c = COUNTRIES[state.country]; try { return new Intl.NumberFormat(c.locale || state.lang, { style: "currency", currency: c.currency, maximumFractionDigits: 0 }).format(n); } catch (e) { return `${n} ${c.currency}`; } }
function budgetRanges() { const b = BUDGETS[COUNTRIES[state.country].currency]; const r = [{ id: `0-${b[0]}`, label: t("upto", { b: money(b[0]) }) }]; for (let i = 0; i < b.length - 1; i++) r.push({ id: `${b[i]}-${b[i + 1]}`, label: `${money(b[i])} – ${money(b[i + 1])}` }); r.push({ id: `${b[b.length - 1]}-`, label: t("over", { a: money(b[b.length - 1]) }) }); return r; }

/* Search bar: every field opens a panel of icon tiles. An option that clashes with what is
   picked in another field is hidden (pairs from the taxonomy: a baby has no "Gamer"
   personality, "Her" has no Father's Day). On phones the panel is a bottom sheet. */
/* our own drawings: a symbol per option in the sprite (scripts/icons.py), named by the option's id */
const icon = (id) => `<svg class="gi" aria-hidden="true"><use href="${window.ICONS || "/assets/icons.svg"}#i-${id}"/></svg>`;
const FIELDS = ["gender", "age", "occasion", "personality", "budget"];
let CLASH = new Set(), OPEN = null;
const clashKey = (a, b) => (a < b ? `${a}|${b}` : `${b}|${a}`);
const fieldEl = (f) => document.querySelector(`.field[data-facet="${f}"]`);
function picks(except) { return ["gender", "age", "occasion", "personality"].filter((f) => f !== except).flatMap((f) => (f === "personality" ? state.sel.personality : state.sel[f] ? [state.sel[f]] : [])); }
function fits(facet, id) { return picks(facet).every((x) => !CLASH.has(clashKey(x, id))); }
function choices(facet) {
  if (facet === "budget") return budgetRanges().map((o, i) => ({ ...o, icon: `budget-${Math.min(i, 4)}` }));
  return state.opts.facets[facet].filter((o) => o.id !== "unisex").map((o) => ({ ...o, icon: o.id }));
}
function prune() { ["gender", "age", "occasion"].forEach((f) => { if (state.sel[f] && !fits(f, state.sel[f])) state.sel[f] = ""; }); state.sel.personality = state.sel.personality.filter((l) => fits("personality", l)); }
function renderPicker(facet) {
  const field = fieldEl(facet), btn = field.querySelector(".pick-btn"), pop = field.querySelector(".pick-pop"), multi = facet === "personality";
  const all = choices(facet), sel = multi ? state.sel.personality : state.sel[facet] ? [state.sel[facet]] : [];
  const shown = sel.map((id) => all.find((o) => o.id === id)).filter(Boolean);
  btn.innerHTML = shown.length ? `<span class="pi">${shown.map((o) => icon(o.icon)).join("")}</span><span class="pl">${esc(shown.map((o) => o.label).join(", "))}</span>` : `<span class="pl">${esc(t("any"))}</span>`;
  field.classList.toggle("set", shown.length > 0);
  const opts = all.filter((o) => facet === "budget" || sel.includes(o.id) || fits(facet, o.id));
  const tile = (id, ic, label, on) => `<button type="button" class="tile${on ? " on" : ""}" data-id="${id}" aria-pressed="${on}"><span class="ti">${icon(ic)}</span><span class="tl">${esc(label)}</span></button>`;
  pop.innerHTML = `<div class="pick-head"><b>${esc(facet === "budget" ? t("budget") : state.titles[facet])}</b>${multi ? `<small>${esc(t("pick"))}</small>` : ""}</div>` +
    `<div class="tiles">${tile("", "gift", t("any"), !sel.length)}${opts.map((o) => tile(o.id, o.icon, o.label, sel.includes(o.id))).join("")}</div>` +
    (multi ? `<div class="pick-foot"><button type="button" class="pick-done">${esc(t("done"))}</button></div>` : "");
}
function renderBar() { FIELDS.forEach(renderPicker); renderCats(); }
/* Advanced search: category tiles under the bar. A category is a hard filter (only perfume, only furniture). */
function renderCats() {
  const cats = (state.opts && state.opts.facets.category) || [], sel = state.sel.category || (state.sel.category = []);
  $("adv-row").hidden = !cats.length;
  $("cats").innerHTML = cats.map((o) => { const on = sel.includes(o.id); return `<button type="button" class="tile${on ? " on" : ""}" data-id="${o.id}" aria-pressed="${on}"><span class="ti">${icon(o.id)}</span><span class="tl">${esc(o.label)}</span></button>`; }).join("");
  $("adv-count").textContent = sel.length; $("adv-count").hidden = !sel.length;
  ["deal-toggle", "deal-card"].forEach((id) => { $(id).setAttribute("aria-pressed", String(!!state.sel.deal)); $(id).classList.toggle("on", !!state.sel.deal); });
}
/* Campaign products only (app/deals.py): the pill next to "Advanced search" and the switch inside it. */
function toggleDeal() { state.sel.deal = !state.sel.deal; track("deal_toggle", { on: state.sel.deal, country: state.country }); renderCats(); search(true); }
function toggleAdv(open) { open = open == null ? $("adv").hidden : open; $("adv").hidden = !open; $("adv-toggle").setAttribute("aria-expanded", String(open)); if (open) track("advanced_open", {}); }
function setOpen(facet) {
  OPEN = facet;
  FIELDS.forEach((f) => { const el = fieldEl(f), on = f === facet; el.querySelector(".pick-pop").hidden = !on; el.classList.toggle("open", on); el.querySelector(".pick-btn").setAttribute("aria-expanded", String(on)); });
  document.body.classList.toggle("picking", !!facet);
}
function choose(facet, id) {
  if (facet === "personality" && id) {
    const p = state.sel.personality;
    if (p.includes(id)) state.sel.personality = p.filter((x) => x !== id); else if (p.length < 3) p.push(id); else return;
  } else { if (facet === "personality") state.sel.personality = []; else state.sel[facet] = id; setOpen(null); }
  renderBar();
  if (state.searched) search(true);
}
function applyI18n(opts) {
  document.documentElement.lang = state.lang;
  const nav = $("nav-blog"); if (nav) { nav.textContent = BLOG_WORD[state.lang] || "Blog"; nav.href = `/blog/${BLOG_LANGS.includes(state.lang) ? state.lang : "en"}/`; }
  if (!(BLOG && BLOG.home)) { $("t-hero").textContent = t("hero"); $("t-sub").textContent = t("sub"); }
  $("go").textContent = t("go"); $("t-sort").textContent = t("sort"); $("more").textContent = t("more");
  $("t-disclosure").textContent = t("disclosure"); $("demo").innerHTML = t("demo"); $("back").textContent = t("back"); $("t-similar").textContent = t("similar");
  ["gender", "age", "occasion", "personality"].forEach((f) => { $("l-" + f).textContent = opts.titles[f]; }); $("l-budget").textContent = t("budget");
  $("t-adv").textContent = t("adv"); $("t-adv-title").textContent = t("advTitle"); $("t-adv-sub").textContent = t("advSub"); $("adv-clear").textContent = t("clear");
  $("t-deal").textContent = t("deal"); $("t-deal-title").textContent = t("dealTitle"); $("t-deal-sub").textContent = t("dealSub");
  CLASH = new Set((opts.clashes || []).map(([a, b]) => clashKey(a, b))); prune(); renderBar();
  const sel = $("sort"); sel.innerHTML = ""; ["relevance", "price_asc", "price_desc"].forEach((k) => { const o = document.createElement("option"); o.value = k; o.textContent = t(k); sel.appendChild(o); }); sel.value = state.sort;
  const ex = $("examples"); ex.innerHTML = ""; EXAMPLES.forEach((e) => { const b = document.createElement("button"); b.type = "button"; b.innerHTML = icon(e.occasion || (e.personality || [])[0] || e.age || e.gender || "gift") + esc([e.gender, e.age, e.occasion, ...(e.personality || [])].filter(Boolean).map((l) => state.labels[l]).join(" · ")); b.onclick = () => { state.sel = { gender: e.gender || "", age: e.age || "", occasion: e.occasion || "", personality: [...(e.personality || [])], budget: "", category: [] }; applyI18n(opts); showSearch(); search(true); }; ex.appendChild(b); });
}
/* Settings menu: the visitor's country is picked automatically (see detect); the menu lets them change it. */
const PICKED = "gd_country";          // set only when the visitor picks a country in the menu
function renderSettings() {
  const c = COUNTRIES[state.country];
  $("settings-flag").textContent = c.flag; $("settings-btn").title = `${t("settings")} · ${c.name}`; $("settings-btn").setAttribute("aria-label", t("settings"));
  $("settings-pop").innerHTML = `<div class="menu-header">${esc(t("country"))}</div>` +
    Object.entries(COUNTRIES).map(([cc, x]) => `<button type="button" class="menu-item" role="menuitemradio" aria-checked="${cc === state.country}" data-country="${cc}"><span class="menu-check">${cc === state.country ? "✓" : ""}</span><span>${x.flag} ${esc(x.name)}</span></button>`).join("") +
    (window.openConsent ? `<div class="menu-sep"></div><button type="button" class="menu-item" role="menuitem" data-cookies="1"><span class="menu-check"></span><span>${esc(t("cookies"))}</span></button>` : "");
}
function toggleSettings(open) { const pop = $("settings-pop"); open = open == null ? pop.hidden : open; pop.hidden = !open; $("settings").classList.toggle("open", open); $("settings-btn").setAttribute("aria-expanded", String(open)); }
async function setCountry(cc, opts = {}) {
  state.country = cc; state.lang = COUNTRIES[cc].lang; state.sel.budget = "";
  renderSettings();
  const o = await GF.options(state.lang); state.labels = {}; Object.values(o.facets).flat().forEach((l) => { state.labels[l.id] = l.label; }); state.titles = o.titles; state.opts = o;
  applyI18n(o);
  if (!BLOG || BLOG.home) { loadUpcoming(); loadShow(); }
  if (state.view === "product" && !opts.keepProduct) { showSearch(); }
  if (state.searched && state.view !== "product") search(true);
}
function params() {
  const p = { country: state.country, sort: state.sort, limit: PAGE, offset: state.offset, age: state.sel.age ? [state.sel.age] : [], occasion: state.sel.occasion ? [state.sel.occasion] : [], personality: state.sel.personality, category: state.sel.category || [] };
  if (state.sel.gender) p.gender = state.sel.gender;
  if (state.sel.deal) p.deal = true;
  if (state.sel.budget) { const [a, b] = state.sel.budget.split("-"); if (a) p.price_min = parseFloat(a); if (b) p.price_max = parseFloat(b); }
  return p;
}
/* The banners under the search bar of a home page (scripts/list_pages.py showcase()): a country page has
   them in its HTML; the detecting home page loads the visitor's country's. */
function showDates() {
  document.querySelectorAll("#show time[data-day]").forEach((el) => {
    const d = new Date(el.dateTime + "T12:00:00");
    el.textContent = d.getTime() < Date.now() - 864e5 ? "" : d.toLocaleDateString(state.lang, { day: "numeric", month: "long" });
  });
}
async function loadShow() {
  const box = $("show"); if (!box) return;
  if (!BLOG) {
    const cc = state.country; let html = "";
    try { const r = await fetch(`/home/${cc.toLowerCase()}.html`); if (r.ok && (r.headers.get("content-type") || "").includes("html")) html = await r.text(); } catch (e) { /* no banners */ }
    if (cc !== state.country) return;
    if (!html.includes("<!--blog-->") || html.includes("<html")) html = "<!--blog-->";      // an unknown path answers with the home page itself
    const [top, news] = html.split("<!--blog-->"), low = $("home-blog");
    box.innerHTML = top; box.hidden = !top;
    if (low) { low.innerHTML = news; low.hidden = !news; }
  }
  showDates();
  if (!box.dataset.bound) { box.dataset.bound = "1"; box.addEventListener("click", (e) => { const a = e.target.closest("[data-show]"); if (a) track("home_banner", { banner: a.dataset.show }); }); }
}
async function loadUpcoming() {
  if (!GF.upcoming) return;
  const cc = state.country; const wrap = $("upcoming-wrap"); wrap.hidden = true;
  let u; try { u = await GF.upcoming(cc); } catch (e) { return; }
  if (!u || cc !== state.country || !u.results.length) return;
  const date = new Date(u.date + "T12:00:00").toLocaleDateString(state.lang, { day: "numeric", month: "long" });
  $("up-title").innerHTML = `${icon(u.occasion)} ${esc(t("up_title", { occ: u.label }))}`;
  $("up-sub").textContent = u.days === 0 ? t("up_today", { occ: u.label }) : t("up_days", { occ: u.label, n: u.days, date });
  $("up-all").textContent = t("up_all", { occ: u.label });
  $("up-all").onclick = () => { track("upcoming_all", { occasion: u.occasion }); state.sel = { gender: "", age: "", occasion: u.occasion, personality: [], budget: "", category: [] }; applyI18n(state.opts); search(true); };
  const grid = $("upcoming"); grid.innerHTML = ""; u.results.forEach((r) => grid.appendChild(card(r)));
  wrap.hidden = false; fitStrip();
}
/* The strip shows only full rows: as many columns as the screen fits, about 8 cards
   (4 x 2, 5 x 2, 3 x 3; 2 x 3 on phones). Runs again on resize and when a broken picture removes a card. */
function fitStrip() {
  const grid = $("upcoming"), cards = [...grid.children];
  if (!cards.length || $("upcoming-wrap").hidden) return;
  const cols = Math.max(1, getComputedStyle(grid).gridTemplateColumns.split(" ").filter(Boolean).length);
  const rows = Math.max(1, Math.round((cols <= 2 ? 6 : 8) / cols));
  const n = Math.max(cols, Math.min(cards.length - (cards.length % cols), cols * rows));
  cards.forEach((c, i) => { c.hidden = i >= n; });
}
window.addEventListener("resize", fitStrip);
new MutationObserver(() => fitStrip()).observe(document.getElementById("upcoming"), { childList: true });
/* ---------------------------------------------------------------- views */
function showSearch() {
  state.view = state.searched ? "results" : "home";
  $("product-wrap").hidden = true; $("results-wrap").hidden = !state.searched; $("bar-wrap").hidden = false; $("hero").hidden = false; if ($("blog-wrap")) $("blog-wrap").hidden = false; listHead();
  document.body.classList.toggle("results-mode", state.searched); document.body.classList.remove("product-mode");
}
async function search(reset, quiet) {       // quiet: a list page filling in its own results (no scroll, no search event)
  state.searched = true; showSearch();
  if (reset) state.offset = 0;
  const data = await GF.search(params());
  if (reset) $("results").innerHTML = "";
  state.total = data.total;
  if (reset && !quiet) {
    const sel = state.sel;
    track("search", { search_term: [sel.gender, sel.age, sel.occasion, ...sel.personality, sel.budget].filter(Boolean).join(" "), gender: sel.gender || "any", age: sel.age || "any", occasion: sel.occasion || "any", personality: sel.personality.join(",") || "any", category: (sel.category || []).join(",") || "any", deal: sel.deal ? "yes" : "no", budget: sel.budget || "any", country: state.country, results: data.total });
    pageView("/search", t("title"));
  }
  $("demo").hidden = !data.demo;
  if (!data.results.length && state.offset === 0) $("results").innerHTML = `<div class="empty">${icon("search")}<span>${t("empty")}</span></div>`;
  data.results.forEach((r) => $("results").appendChild(card(r)));
  state.offset += data.results.length;
  const names = [...(state.sel.deal ? ["deal"] : []), ...(state.sel.category || []), state.sel.gender, state.sel.age, state.sel.occasion, ...state.sel.personality].filter(Boolean).map((l) => (l === "deal" ? t("deal") : state.labels[l] || l));
  $("title").textContent = names.length ? `${t("title")} · ${names.join(" · ")}` : t("title");
  $("count").textContent = t("found", { n: data.total });
  $("more").hidden = state.offset >= data.total;
  if (reset && !quiet) $("results-wrap").scrollIntoView({ behavior: "smooth", block: "start" });
}
function partnerCard(r) {   // a partner shop's product (scripts/partners.py): every link opens its Instagram post
  const el = document.createElement("article"); el.className = "card partner-card";
  const to = `href="${esc(r.link)}" target="_blank" rel="noopener"`;
  el.innerHTML = `<a class="thumb" ${to}><img src="${esc(r.image)}" alt="" loading="lazy"><span class="badge shop">${esc(r.merchant)}</span><span class="badge insta">Instagram</span></a>
    <div class="body"><h4><a ${to}>${esc(r.title)}</a></h4><div class="desc">${esc(r.description)}</div><div class="why"></div>
    <div class="foot"><span class="price ask">${esc(r.price_text)}</span><a class="buy" ${to}>${esc(r.view)} →</a></div></div>`;
  el.querySelectorAll("a").forEach((a) => { a.onclick = () => track("partner_click", { item_id: r.id, item_name: r.title, merchant: r.merchant, from: state.view }); });
  return el;
}
function card(r) {
  if (r.partner) return partnerCard(r);
  const el = document.createElement("article"); el.className = "card";
  const thumb = r.image ? `<img src="${esc(r.image)}" alt="" loading="lazy">` : `<span class="noimg" aria-hidden="true">${icon("gift")}</span>`;
  const match = r.match != null ? `<span class="badge match">${t("match", { n: r.match })}</span>` : "";
  const pics = r.gallery > 1 ? `<span class="badge pics">${icon("camera")} ${r.gallery}</span>` : "";
  const was = r.rrp_text ? `<s class="was">${esc(r.rrp_text)}</s>` : "";
  const deal = r.deal ? `<span class="badge deal">${r.deal.off ? `−${r.deal.off}%` : "%"}</span>` : "";
  el.innerHTML = `<a class="thumb" href="${esc(r.detail)}" data-id="${esc(r.id)}">${thumb}<span class="badge shop">${esc(r.merchant)}</span>${match}${deal}${pics}</a>
    <div class="body"><h4><a href="${esc(r.detail)}" data-id="${esc(r.id)}">${esc(r.title)}</a></h4><div class="desc">${esc(r.description)}</div>
    <div class="why">${r.why.map((w) => `<span>${esc(w)}</span>`).join("")}</div>
    <div class="foot"><span class="price">${esc(r.price_text)} ${was}</span><a class="buy" href="${esc(r.link)}" target="_blank" rel="nofollow sponsored noopener">${t("view")} →</a></div></div>`;
  el.querySelectorAll("a[data-id]").forEach((a) => { a.onclick = (e) => { e.preventDefault(); openProduct(a.dataset.id, true); }; });
  el.querySelector(".buy").onclick = () => track("shop_click", { item_id: r.id, item_name: r.title, merchant: r.merchant, price: r.price, currency: r.currency, from: state.view });
  const img = el.querySelector(".thumb img");
  if (img) img.onerror = () => { el.remove(); reportBroken(r.id); };
  return el;
}
const reported = new Set();
function reportBroken(id) { if (reported.has(id) || !GF.broken) return; reported.add(id); GF.broken(id).catch(() => {}); }
async function openProduct(id, push) {
  if (push) history.pushState({ product: id }, "", `/p/${id}/`);
  state.view = "product"; state.product = id;
  document.body.classList.add("product-mode"); document.body.classList.remove("results-mode");
  $("hero").hidden = true; $("bar-wrap").hidden = true; $("results-wrap").hidden = true; $("product-wrap").hidden = false; if ($("blog-wrap")) $("blog-wrap").hidden = true; listHead();
  $("product").innerHTML = `<div class="loading">${t("loading")}</div>`; $("similar").innerHTML = ""; $("t-similar").hidden = true;
  window.scrollTo({ top: 0 });
  const d = await GF.product(id);
  if (!d) { $("product").innerHTML = `<div class="empty">${t("notfound")}</div>`; return; }
  renderProduct(d);
  track("view_item", { item_id: d.id, item_name: d.title, merchant: d.merchant, price: d.price, currency: d.currency, country: state.country });
  pageView(`/p/${id}/`, d.title);
}
function renderProduct(d) {
  const imgs = d.images && d.images.length ? d.images : [];
  const gallery = imgs.length
    ? `<div class="gallery"><div class="main"><img id="g-main" src="${esc(imgs[0])}" alt="${esc(d.title)}"></div>${imgs.length > 1 ? `<div class="thumbs">${imgs.map((u, i) => `<button type="button" class="${i === 0 ? "on" : ""}" data-src="${esc(u)}"><img src="${esc(u)}" alt="" loading="lazy"></button>`).join("")}</div>` : ""}</div>`
    : `<div class="gallery"><div class="main emoji">${icon("gift")}</div></div>`;
  const labels = Object.entries(d.labels || {}).filter(([, ls]) => ls.length).map(([facet, ls]) => `<div class="facet-row"><span class="facet-name">${esc(t(facet))}</span>${ls.map((l) => `<span class="chip ${facet}">${esc(l.label)}</span>`).join("")}</div>`).join("");
  const details = DETAIL_KEYS.filter((k) => d.details && d.details[k]).map((k) => `<div class="row"><dt>${esc(t(k))}</dt><dd>${esc(d.details[k])}</dd></div>`).join("");
  const meta = [d.brand ? `<div class="row"><dt>${esc(t("brand"))}</dt><dd>${esc(d.brand)}</dd></div>` : "", d.category ? `<div class="row"><dt>${esc(t("category"))}</dt><dd>${esc(d.category)}</dd></div>` : "", d.product_type && d.product_type !== d.category ? `<div class="row"><dt>${esc(t("category"))}</dt><dd>${esc(d.product_type)}</dd></div>` : ""].join("");
  const kws = (d.keywords || []).length ? `<div class="keywords"><span class="facet-name">${esc(t("keywords"))}</span>${d.keywords.map((k) => `<span class="chip kw">${esc(k)}</span>`).join("")}</div>` : "";
  const was = d.rrp_text ? `<s class="was">${esc(t("was", { p: d.rrp_text }))}</s>` : "";
  const longDesc = d.details && d.details.short_description && d.details.short_description !== d.description ? d.description : d.description;
  $("product").innerHTML = `${gallery}
    <div class="info">
      <div class="shopline"><span class="badge shop">${esc(d.merchant)}</span>${d.brand ? `<span class="brand">${esc(d.brand)}</span>` : ""}</div>
      <h1>${esc(d.title)}</h1>
      <div class="priceline"><span class="price">${esc(d.price_text)}</span>${was}${d.deal && d.deal.off ? `<span class="off">−${d.deal.off}%</span>` : ""}</div>
      ${d.deal && d.deal.text ? `<div class="voucher">${icon("deal")}<span><b>${esc(t("dealCode"))}${d.deal.code ? `: <code>${esc(d.deal.code)}</code>` : ""}</b><small>${esc(d.deal.text)}</small></span></div>` : ""}
      <a class="cta" href="${esc(d.link)}" target="_blank" rel="nofollow sponsored noopener">${esc(t("shop", { shop: d.merchant }))}</a>
      ${labels ? `<div class="fits"><h3>${esc(t("fits"))}</h3>${labels}</div>` : ""}
      ${d.why_gift ? `<div class="whygift"><h3>${esc(d.why_title)}</h3><p>${esc(d.why_gift)}</p></div>` : ""}
      <p class="longdesc">${esc(d.own || longDesc)}</p>
      ${kws}
      ${meta || details ? `<dl class="details"><h3>${esc(t("details"))}</h3>${meta}${details}</dl>` : ""}
    </div>`;
  $("product").querySelector(".cta").onclick = () => track("shop_click", { item_id: d.id, item_name: d.title, merchant: d.merchant, price: d.price, currency: d.currency, from: "product" });
  $("product").querySelectorAll(".thumbs button").forEach((b) => { b.onclick = () => { $("g-main").src = b.dataset.src; $("product").querySelectorAll(".thumbs button").forEach((x) => x.classList.toggle("on", x === b)); }; b.querySelector("img").onerror = () => b.remove(); });
  const main = $("g-main");
  if (main) main.onerror = () => { const left = imgs.filter((u) => u !== main.src && u !== main.getAttribute("src")); if (left.length) { imgs.splice(0, imgs.length, ...left); main.src = left[0]; } else { reportBroken(d.id); $("product").querySelector(".gallery").innerHTML = `<div class="main emoji">${icon("gift")}</div>`; } };
  document.title = `${d.title} · giftdetect.com`;
  const sims = d.similar || []; $("t-similar").hidden = !sims.length; $("similar").innerHTML = ""; sims.forEach((r) => $("similar").appendChild(card(r)));
}
/* Which country to open: ?country=XX in the link (a partner site such as osegi.com passes the
   visitor's country), else the one the visitor picked in the settings menu, else the country
   they are visiting from (Cloudflare IP geolocation via /api/geo; neighbours without their
   own catalog map to the closest one), else their browser language, else the first one. */
// neighbours for visitors whose country has no catalog (yet), in order of preference
const NEAR = { LI: ["CH", "AT", "DE"], CH: ["DE", "AT"], LU: ["BE", "FR", "DE"], BE: ["NL", "FR"], MC: ["FR"], NZ: ["AU", "GB"], PT: ["ES", "BR"],
  NO: ["SE", "DK"], AT: ["DE"], IE: ["GB"], CA: ["US"], FI: ["SE"], DK: ["SE", "DE"], PL: ["DE"], RO: ["DE"] };
function fetchGeo() { return fetch("/api/geo", { cache: "no-store" }).then((r) => (r.ok ? r.json() : {})).then((j) => (j.country || "").toUpperCase()).catch(() => ""); }
function linkCountry() {
  const q = (new URLSearchParams(location.search).get("country") || "").toUpperCase();
  return [q, ...(NEAR[q] || [])].find((c) => c && COUNTRIES[c]) || null;
}
async function detect(geoP) {
  const fromLink = linkCountry(); if (fromLink) return fromLink;
  try { const s = localStorage.getItem(PICKED); if (s && COUNTRIES[s]) return s; } catch (e) {}
  const lang = (navigator.language || "en").slice(0, 2).toLowerCase();
  let geo = await geoP;
  const byLang = { de: "DE", nl: "NL", fr: "FR", tr: "TR", en: "US", pl: "PL", it: "IT", es: "ES", sv: "SE", fi: "FI", pt: "BR", da: "DK", ro: "RO", nb: "SE", no: "SE" }[lang];
  return [geo, ...(NEAR[geo] || []), byLang, "US"].find((c) => c && COUNTRIES[c]) || Object.keys(COUNTRIES)[0];
}
function linkSearch(qs) {
  const q = new URLSearchParams(qs), one = (k, f) => { const v = q.get(k); return v && state.opts.facets[f].some((o) => o.id === v) ? v : ""; };
  const many = (k, f, n) => (q.get(k) || "").split(",").filter((v) => state.opts.facets[f] && state.opts.facets[f].some((o) => o.id === v)).slice(0, n);
  const num = (k) => { const v = parseFloat(q.get(k)); return v > 0 ? String(v) : ""; };
  const sel = { gender: one("gender", "gender"), age: one("age", "age"), occasion: one("occasion", "occasion"), personality: many("personality", "personality", 3), category: many("category", "category", 20), budget: "", deal: q.get("deal") === "1" };
  if (num("max") || num("min")) sel.budget = `${num("min") || 0}-${num("max")}`;
  if (![sel.gender, sel.age, sel.occasion, sel.budget, sel.deal, ...sel.personality, ...sel.category].some(Boolean)) return false;
  state.sel = sel; prune(); renderBar(); if (sel.category.length) toggleAdv(true); return true;
}
function route() { const m = location.pathname.match(/^\/p\/([A-Za-z0-9_-]+)/); return m ? m[1] : null; }
async function init() {
  const geoP = fetchGeo();
  COUNTRIES = await GF.countries();
  $("settings-btn").onclick = (e) => { e.stopPropagation(); toggleSettings(); };
  $("settings-pop").onclick = (e) => {
    e.stopPropagation();
    const item = e.target.closest("[data-country]"), cookies = e.target.closest("[data-cookies]");
    toggleSettings(false);
    if (cookies && window.openConsent) window.openConsent();
    if (!item) return;
    const cc = item.dataset.country; try { localStorage.setItem(PICKED, cc); } catch (err) {}
    track("country_pick", { country: cc, from: state.country });
    if (BLOG && (BLOG.fixed ? cc !== state.country : COUNTRIES[cc].lang !== BLOG.lang)) {       // the same page for the new country or language, if there is one
      const alt = document.querySelector(`link[rel="alternate"][hreflang="${COUNTRIES[cc].lang}-${cc}"]`) || (BLOG.fixed ? null : document.querySelector(`link[rel="alternate"][hreflang="${COUNTRIES[cc].lang}"]`));
      if (alt) { location.href = new URL(alt.href).pathname; return; }
      if (BLOG.fixed) { location.href = `/${cc.toLowerCase()}/`; return; }
    }
    if (cc !== state.country) setCountry(cc);
  };
  document.addEventListener("click", () => toggleSettings(false));
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") toggleSettings(false); });
  $("bar").onsubmit = (e) => { e.preventDefault(); setOpen(null); search(true); };
  $("bar").addEventListener("click", (e) => {
    const field = e.target.closest(".field"); if (!field) return;
    e.stopPropagation(); toggleSettings(false);
    const facet = field.dataset.facet, tile = e.target.closest(".tile");
    if (tile) choose(facet, tile.dataset.id);
    else if (e.target.closest(".pick-done")) setOpen(null);
    else if (!e.target.closest(".pick-pop")) setOpen(OPEN === facet ? null : facet);
  });
  document.addEventListener("click", () => setOpen(null)); document.addEventListener("keydown", (e) => { if (e.key === "Escape") setOpen(null); });
  $("adv-toggle").onclick = () => toggleAdv();
  $("deal-toggle").onclick = toggleDeal; $("deal-card").onclick = toggleDeal;
  $("adv-clear").onclick = () => { state.sel.category = []; state.sel.deal = false; renderCats(); if (state.searched) search(true); };
  $("cats").addEventListener("click", (e) => { const b = e.target.closest(".tile"); if (!b) return; const a = state.sel.category, i = a.indexOf(b.dataset.id); if (i >= 0) a.splice(i, 1); else a.push(b.dataset.id); renderCats(); search(true); });
  $("more").onclick = () => search(false);
  $("sort").onchange = (e) => { state.sort = e.target.value; search(true); };
  const goHome = (e) => { if (BLOG && !BLOG.home) return; e.preventDefault(); if (state.view === "product") history.pushState({}, "", BASE); state.searched = false; showSearch(); document.title = TITLE0; window.scrollTo({ top: 0 }); };
  $("home").href = (BLOG && BLOG.root) || "/"; $("home").onclick = goHome;
  $("back").onclick = (e) => { e.preventDefault(); if (state.view === "product") history.pushState({}, "", BASE); showSearch(); document.title = TITLE0; if (state.searched) $("results-wrap").scrollIntoView({ block: "start" }); };
  window.addEventListener("popstate", () => { const id = route(); if (id) openProduct(id, false); else { showSearch(); document.title = TITLE0; } });
  const pid = route();
  if (pid) {
    const p = await GF.product(pid);
    if (p) { await setCountry(COUNTRIES[p.country] ? p.country : await detect(geoP), { keepProduct: true }); state.view = "product"; state.product = pid; document.body.classList.add("product-mode"); $("hero").hidden = true; $("bar-wrap").hidden = true; $("product-wrap").hidden = false; renderProduct(p); }
    else await setCountry(await detect(geoP));
  } else if (BLOG) {
    // the visitor's own country when it speaks the page's language, else the language's main country
    const cc = BLOG.fixed && COUNTRIES[BLOG.country] ? BLOG.country : await detect(geoP);
    await setCountry(COUNTRIES[cc] && COUNTRIES[cc].lang === BLOG.lang ? cc : COUNTRIES[BLOG.country] ? BLOG.country : cc);
    pageView(location.pathname, document.title);
    document.querySelectorAll("a.blog-cta").forEach((a) => { a.onclick = (e) => { if (!linkSearch(new URL(a.href).search)) return; e.preventDefault(); track("blog_cta", { href: a.getAttribute("href"), page: location.pathname }); search(true); }; });
    if (BLOG.sel && linkSearch("?" + BLOG.sel)) { LIST_KEY = selKey(); search(true, true); }
    else if (BLOG.home && linkSearch(location.search)) search(true);
  } else {
    await setCountry(await detect(geoP)); pageView("/", "giftdetect.com");
    if (linkSearch(location.search)) search(true);
  }
  GF.stats().then((s) => { const h = s.model && s.model.holdout ? Object.entries(s.model.holdout).map(([k, v]) => `${k} F1 ${v.micro_f1}`).join(" · ") : ""; $("stats").textContent = `${s.products} products · text-mining model: ${h}`; });
}
init();
