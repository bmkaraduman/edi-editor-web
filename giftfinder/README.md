# giftdetect.com – text-mining tabanlı hediye arama motoru

Canlı alan adı: **giftdetect.com** (kod adı GiftFinder; eski ad idea.gift).

Cinsiyet, yaş, özel gün ve karakter seçimine (ya da serbest metne) göre hediye
öneren çok dilli bir site. Ürünler, her ülkenin **affiliate programı olan yerel
mağazalarından** gelir; arama motoru ürün **başlığı + açıklaması** üzerinde
text mining ile çalışır.

| Ülke | Dil | Para | Mağazalar (affiliate ağı) |
|------|-----|------|---------------------------|
| 🇺🇸 US | en | USD | Amazon (Associates), Etsy (Awin), Uncommon Goods / Target / Walmart (impact.com) |
| 🇩🇪 DE | de | EUR | Amazon.de (PartnerNet), OTTO, Etsy, Thalia, Douglas (Awin) |
| 🇹🇷 TR | tr | TRY | Trendyol (Ortaklık Programı), Hepsiburada / Çiçeksepeti / n11 (Gelirortakları), Amazon.com.tr |
| 🇳🇱 NL | nl | EUR | bol.com (Partnerprogramma), Amazon.nl, Coolblue / Etsy (Awin), Wehkamp (Daisycon) |
| 🇫🇷 FR | fr | EUR | Amazon.fr (Partenaires), Fnac, Cdiscount, Etsy, Nature & Découvertes (Awin) |

Sitede **19 ülke** açık (`ACTIVE_COUNTRIES`): DE, NL, FR, US ile birlikte GB, IE, CA, AU,
AT, CH, BE, PL, IT, ES, SE, FI, DK, BR, RO. Ürünler Awin feed'lerinden gelir (Ankashop yayıncı
hesabı, tanıtım alanı giftdetect.com). Awin'de yalnızca tek mağazası olan ülkeler (CZ, BG, UA,
SA, JP, KR, VN, KG, AD, PT) ve TR açılmadı; mağaza sayısı artınca listeye eklenir.

| Dil | Ülkeler | Para |
|-----|---------|------|
| en | US, GB, IE, CA, AU | USD, GBP, EUR, CAD, AUD |
| de | DE, AT, CH | EUR, CHF |
| nl / fr | NL, BE / FR | EUR |
| pl, it, es, sv, fi, da, pt, ro | PL, IT, ES, SE, FI, DK, BR, RO | PLN, EUR, SEK, DKK, BRL, RON |

İlk beş dil (en, de, tr, nl, fr) koddaki tablolarda durur. Sonradan eklenen diller
`app/i18n/<dil>.json` dosyalarındadır: arayüz metinleri, çerez metni, filtre etiketleri,
sözlük (lexicon), stopword'ler, "hediye" kelimesi, sentetik eğitim şablonları ve kural
kelimeleri tek dosyada; yükleyici (`app/i18n/__init__.py`) bunları taxonomy, preprocess,
augment, rules ve web arayüzüne (export sırasında `window.I18N_EXTRA`) ekler. Yeni dil =
yeni dosya. Fiyat biçimi ülkeye göre (`config.PRICE_STYLE`, tarayıcıda `Intl.NumberFormat`),
özel günler ülkeye göre (`app/occasions.py`: Mothering Sunday, San Giuseppe, Reyes Magos,
Sint-Niklaas, Dia dos Namorados, İsveç/Finlandiya Kasım Babalar Günü ...).

Ziyaretçinin ülkesi otomatik açılır: önce ayarlar menüsünde (sağ üstteki 🌐 düğmesi)
kendi seçtiği ülke, yoksa girdiği ülke (Cloudflare IP konumu, `GET /api/geo`;
`functions/api/geo.js` Pages Function'ı, FastAPI'de `CF-IPCountry` başlığı; katalog
olmayan komşular en yakına: LI → CH, LU → BE, MC → FR, NZ → AU, PT → ES, NO → SE), yoksa
tarayıcı dili, yoksa US. Bağlantıda `?country=DE` varsa (ör. osegi.com tanıtım kartı
ziyaretçinin ülkesini geçirir) o ziyaret için o ülke açılır; menüdeki seçim değiştirilmez.

## Hızlı başlangıç

```bash
cd giftfinder
python3 -m venv .venv && source .venv/bin/activate   # bağımlılıklar .venv'de; her yeni kabukta activate
./setup.sh                      # bağımlılıklar + seed katalog + model eğitimi
uvicorn app.main:app --reload   # http://127.0.0.1:8000
python3 -m pytest tests         # 29 test
```

`.venv` etkin değilse komutları `.venv/bin/python …` ile çalıştır.

Docker: `docker build -t giftfinder . && docker run -p 8000:8000 --env-file .env giftfinder`

## Nasıl çalışıyor

```
app/taxonomy.py        4 facet (gender / age / occasion / personality), 38 etiket,
                       her etiket için 5 dilde sözlük (lexicon)
app/data/concepts.py   88 elle etiketlenmiş hediye konsepti × 5 dil (eğitim verisi)
scripts/build_seed.py  konseptleri ülke başına 3 mağaza listesine çevirir, metni
                       sözlük cümleleriyle zenginleştirir -> app/data/catalog.json
app/ml/train.py        TF-IDF (kelime 1-2gram + karakter 3-5gram) + sözlük-isabet
                       kanalı -> facet başına one-vs-rest lojistik regresyon
app/ml/search.py       sıralama = metin benzerliği (kosinüs) + seçilen facet
                       olasılıkları; serbest metindeki ipuçları ("babam", "balık")
                       sözlükten facet'e çevrilir. Feed etiketlerine 0.75 güven
                       (elle etiketler 1.0); filtresiz ana sayfa karışımında
                       "hediye" demeyen feed satırları geri planda kalır
app/data/rules.py      kategori/keyword/ürün adı -> facet kural listesi (~45 kural, 5 dil)
                       + hediyelik puanı (şarap 1.0, ofis malzemesi 0.05)
app/ml/labeling.py     yeni feed ürünlerini etiketler: kurallar > güçlü alan sözlüğü
                       (başlık, kategori yolu, ürün tipi, keywords, marka) > açıklama
                       sözlüğü (≥2 isabet, kuralın karar vermediği facet'te) > sınıflandırıcı
app/sources/           Amazon PA-API 5 (SigV4 imzalı), Awin ürün feed'i, genel
                       CSV / Google Shopping feed (Trendyol, Hepsiburada, bol.com…)
scripts/ingest.py      yapılandırılmış kaynaklardan çek -> etiketle -> kataloğa ekle
app/occasions.py       ülkeye göre tarihli özel günler (Noel 24/25, Sevgililer, Anneler /
                       Babalar Günü; DE Vatertag = Christi Himmelfahrt) -> en yakın gün
app/main.py            FastAPI: /api/search, /api/product/{id}, /api/upcoming (ana sayfa
                       "yaklaşan gün" şeridi), /go/{id} (affiliate
                       yönlendirme), /p/{id} (ürün detay sayfası, SEO başlık/og:image ile)
web/                   5 dilli vitrin + ürün detay sayfası (galeri, etiketler, keywords,
                       detaylar, benzer ürünler); provider_api.js sunucu,
                       provider_static.js tarayıcı içi sıralama (statik demo)
```

### Eğitim sonuçları (konsept bazlı %20 hold-out, görülmemiş ürün tipleri)

| Facet | micro-F1 | macro-F1 |
|-------|---------:|---------:|
| gender | 0.85 | 0.38 |
| age | 0.77 | 0.63 |
| occasion | 0.73 | 0.66 |
| personality | 0.79 | 0.81 |

Bölme konsept bazında yapıldığı için test setindeki ürün tipleri eğitimde hiç
görülmemiştir; sayılar gerçek feed'lerdeki genellemeyi yansıtır. Eğitim sırasında
"ipucu tutarlı" gürültü eklenir: rastgele bir özel gün/karakter cümlesi
(ör. *"Idéal pour la fête des pères"*) ve etiketi metne eklenir, böylece model
açık ipuçlarını ürün tipi önyargısından üstün tutmayı öğrenir.

### Vitrin kuralları

* **Resmi olmayan ürün gösterilmez.** Ingest her görseli gerçekten indirir
  (`app/sources/images.py`, 32 paralel istek; `VERIFY_IMAGES=0` ile atlanır): 404 /
  görsel olmayan yanıt → ürün atılır, kırık galeri görselleri silinir. Tarayıcıda yine de
  yüklenemeyen bir kart kendini kaldırır ve `POST /api/broken/{id}` ile bildirir; ürün
  `app/data/hidden.jsonl`'a yazılıp bir daha gösterilmez. Seed (demo) ürünler yalnızca
  henüz gerçek ürünü olmayan ülkelerde görünür ve orada "Demo katalog" uyarısı çıkar.
* **Aynı ürün tekrar gösterilmez.** Üç anahtar birlikte çalışır
  (`app/ml/search.py: dedupe_keys`): varyant kökü (başlık ilk ayırıcıda kesilir,
  ölçü/renk sözcükleri atılır, ilk 3 sözcük + mağaza), görsel URL'si (varyantlar çoğu
  zaman aynı fotoğrafı paylaşır) ve ürün ailesi (mağaza + ilk 2 sözcük: "Chateau
  Purcari …", "Personalisierte Foto …"). Ayrıca bir mağaza her 12'lik sonuç bloğunda
  en fazla 4 kart alır; fazlası listenin sonuna kayar. Ana sayfadaki yaklaşan gün
  şeridi de aynı aramadan geçer.
* **Hediye olmayan ürün kataloğa girmez.** Awin satırının kendi kategorisi hiç hediye
  olmayan bir aralıktaysa (`app/sources/awin.py: NOT_GIFT_CATEGORIES`: ofis malzemesi,
  kablo, yazıcı, bilgisayar parçası, mobilya (büyük mobilya hariç, aşağıya bakın), bahçe aleti, vitamin ...) ya da başlık /
  kategori / anahtar kelimeleri bir "hediye değil" kuralına takılırsa (vida, musluk,
  inşaat malzemesi, yedek parça, yedek başlık / düze, tıbbi ölçüm, eczane ürünü (tablet,
  takviye), temizlik, ofis mobilyası, IT parçası; tüm site dillerinde, `app/data/rules.py`
  ve `app/i18n/*.json`) ürün ingest'te atlanır. Kural kelimesi boşluklu ve yıldızlı olabilir
  ("wood screw*" = "wood screws" da). Create-a-Feed, reklamveren
  seçilince kategori filtresini yok saydığı için eleme bizde yapılır. `veto` kuralları
  güçlü hediye kurallarını da ezer ("Kitchen faucet" mutfak hediyesi değildir).
* **Hediyelik puanı.** Kurallardan gelen 0-1 arası puan sıralamayı çarpar; 0.15 altı
  kataloğa girmez, filtresiz ana sayfa karışımına yalnızca 0.5 üstü girer. 0.9+ puanlı
  bir kural (kalem seti) ofis kuralını ezer.
* **Etiket güveni.** Elle etiket 1.0, kural etiketi 0.9, sözlük/sınıflandırıcı 0.75;
  "% passend" rozeti buna göre değişir.
* **Eğitim.** `app/ml/train.py` seed konseptlerin yanına en fazla 1500 kural-etiketli
  gerçek feed ürünü ekler (gerçek mağaza dili); ingest sonrası `python3 -m app.ml.train`.

### Kategori ve gelişmiş arama

Beşinci facet `category` (20 değer: parfüm, çiçek, giyim, takı, elektronik, oyun, oyuncak,
mobilya, ev, mutfak, otomobil, bahçe…). Arama çubuğunun altındaki **Gelişmiş arama**
düğmesi kategori kutucuklarını açar; seçilen kategori **kesin filtredir**
(`/api/search?category=furniture&category=perfume`).

* Feed ürünleri kategoriyi `app/data/rules.py` kurallarından alır (`RULE_CATEGORY` + flowers,
  car_accessories, toys, board_games, kitchenware, vouchers, seating kuralları). Birden çok
  kural eşleşirse ürün tipi kazanır (`taxonomy.CATEGORY_PRIORITY`: "Couchtisch" mobilyadır,
  kahve değil). Kural yoksa sınıflandırıcı emin olduğunda (≥ 0.5) doldurur.
* Kategori facet'inden önce ingest edilmiş ürünler için yeniden ingest gerekmez: indeks
  kurulurken kurallardan hesaplanır. Modelin kategori başlığı için `python3 -m app.ml.train`
  bir kez çalıştırılmalıdır (eski modelle de çalışır, o zaman yalnızca kurallar kullanılır).
* Büyük mobilya (2'li / 3'lü kanepe, köşe takımı, berjer, sehpa, yemek masası ve sandalyesi,
  baza, gardırop, şifonyer, kitaplık; tüm site dillerinde `seating` kuralı) hediye önceliği
  düşük (0.1) olduğu için normal aramalarda çıkmaz; **Mobilya** kategorisi seçilince ya da
  "sofa" yazılınca listelenir (kategori seçimi hediye eşiğini kaldırır). Kuralın `keep`
  işareti ürünü 0.15 eşiğine rağmen kataloğa alır; Awin'in Sofas / Furniture / Tables /
  Chairs kategorileri (`FURNITURE_CATEGORIES`) yalnızca böyle bir ürün için açılır. Kılıf ve
  minder (`furniture_covers`) ev tekstilidir, mutfak dolabı / modüler mutfak (`kitchen_units`)
  ve vetolu ürünler (yedek parça, ofis mobilyası) katalogda yoktur. Genel "mobilya" kuralı
  (raf, "Möbel" kategorisi) kategoriyi etiketler ama ürünü tek başına kataloğa almaz.

### Kampanyalı ürünler

Bir ürün şu üç durumdan birinde "kampanyalı" sayılır (`app/deals.py`):

- mağazanın feed'i bugünkü fiyatın %5–%80 üstünde bir eski fiyat veriyorsa (kartta `−25%` rozeti),
- feed satırında tutar içeren bir kupon metni varsa ("10% Rabatt mit Gutscheincode X"; "ücretsiz kargo" sayılmaz),
- mağazanın, katıldığımız bir Awin programında süren bir teklifi/kuponu varsa (Awin Offers API; mağazaların
  kampanyaları yayıncıya bu teklifler olarak gelir). Bunun için `.env` içine `AWIN_API_TOKEN` gerekir
  (ui.awin.com/awin-api); yoksa bu kısım boş kalır, ilk ikisi çalışır. Export başında `deals.refresh()`
  teklifleri `app/data/offers.json` dosyasına yazar; arama motoru yalnızca bu dosyayı okur.

Sitede: arama çubuğunun altındaki **Kampanyalar** düğmesi ve gelişmiş aramadaki anahtar (`deal=1`), her ülkede
yeterli ürün varsa bir kampanya listesi (`/de/geschenke/im-angebot/`) ve ana sayfada, yaklaşan vesile bannerının
üstünde kampanya şeridi. Ürün sayfasında kupon kodu kutusu gösterilir.

### Günlük blog

Masaüstü uygulamasındaki "giftdetect-daily-blog" zamanlanmış görevi her gün 09:40'ta dünyadan hediye
konulu üç yazı yazar (doğrulanabildiği kadarı gerçek haber, kalanı tek bir gelenek, bayram ya da zanaat
üzerine kaynaklı yazı; kurallar `content/blog/WRITING.md`, "The daily three"), tüm dillere çevirtir,
siteyi yeniden derler, yayınlar ve `content/blog` klasörünü commit eder. Blog dizini en yeni 24 tarihli
yazıyı gösterir, hepsi `/blog/<dil>/archive/` sayfasındadır; anasayfanın altındaki satır en yenileri
gösterir. Her yazı dil başına bir sayfa ekler: `check_dist.py` dosya sayısını yazar ve Cloudflare
Pages'in 20.000 dosya sınırına 1.500 kala uyarır, aşılırsa yayını durdurur.

### Haftalık güncelleme

Haftada bir kez katalog baştan kurulur (`scripts/weekly.sh`):

1. **Hangi mağazalar açık:** Awin'in feed listesi okunur (`app/sources/awin_feeds.py`).
   Üyeliği "active" olan her mağazanın feed'i, ana bölgesi olan ülkeye ve o ülkenin diline
   göre seçilir. Yeni onaylanan mağaza o hafta kataloğa girer, ayrılan mağaza çıkar; bir
   ülke ilk mağazası onaylanınca kendiliğinden açılır (`ACTIVE_COUNTRIES` içindeyse).
   `.env` içindeki `AWIN_FEED_ALL_<CC>` listeleri artık yalnızca yedektir (liste okunamazsa)
   ve feed anahtarının kaynağıdır. `python3 scripts/awin_feeds.py` durumu yazar.
2. **Taze ingest:** her ülkenin feed ürünleri o günkü feed'lerden yeniden kurulur; mağazanın
   artık satmadığı ürün silinir. Feed'i çöken ülke bir önceki haftanın ürünlerini korur.
   Bir feed'den en çok `AWIN_MAX_ROWS` (150.000) satır okunur.
3. **Eğitim, temizlik, derleme, kontrol:** katalogdan çıkan ürünlerin metinleri silinir
   (`product_texts.py prune`), `dist/` kurulur ve `check_dist.py` ile denetlenir.

Görev ingest'ten önce, henüz katılmadığımız Awin programlarına da başvurur
(`python3 scripts/awin_join_targets.py`: feed'i olan, sitenin ülkelerindeki, yetişkin ya da
hediye dışı olmayan mağazalar; haftada en çok 40). Başvuru Chrome'daki açık Awin oturumuyla
yapılır; oturum kapalıysa adım atlanır. Hemen onaylanan mağaza aynı hafta kataloğa girer.

İşi her pazartesi masaüstü uygulamasındaki zamanlanmış Claude görevi başlatır
("giftdetect-weekly"): `weekly.sh` bittikten sonra yeni öne çıkan ürünlerin metinlerini
yazar, yeniden derler, yayınlar ve `content/products/` değişikliklerini commit eder.
Görev bu Mac'te çalışır; feed anahtarı ve Cloudflare oturumu burada olduğu için.
`.github/workflows/giftdetect-deploy.yml` aynı derlemeyi GitHub'da yapar, ama secret'lar
girilene kadar yalnızca elle başlatılır.

### Ürün metinleri

Mağazaların ürün açıklamaları aynı feed'i okuyan her sitede aynıdır. Her ürün için zamanla
kendi metinlerimizi yazarız (`content/products/<CC>.json`, Claude yazar; günlük görev
günde 1000 ürün): kendi başlığımız (`n`), kendi cümlelerimizle bir açıklama (`d`) ve
"neden iyi bir hediye" (`w`). Metni olan ürünün dizine giren kendi sayfası vardır
(`/p/<id>/`, canonical kendisi, Product yapısal verisi, `sitemap-products-<n>.xml`);
metni olmayan ürün mağazanın metniyle açılır ve dizine girmez. Kendi başlığımız
sayfada, kartlarda ve `<title>`'da mağazanınkinin yerine geçer; aramada mağazanın
başlığı kullanılmaya devam eder.

Cloudflare Pages bir dağıtımda en çok 20000 dosya kabul eder, bu yüzden ürün sayfaları
dosya değildir: `dist/pdata/<id'nin ilk 3 karakteri>.json` her ürünün head ve gövdesini,
`dist/pdata/shell-<CC>.tpl` çevresindeki sayfayı tutar; `functions/p/[[path]].js`
(Pages Function) ikisini birleştirir, metni olmayan ürüne 404.html'i 404 durumuyla verir.
Uygulama açıklama ve hediye nedenini de bu dosyalardan okur (`items-<CC>.json` 25 MB
sınırının altında kalsın diye orada yoklar).

```bash
python3 scripts/product_texts.py todo /tmp/texts --limit 1000          # metni olmayanlar: batch-<n>.json
python3 scripts/product_texts.py todo-titles /tmp/titles --limit 1000  # metni olup başlığımız olmayanlar
# ... her batch için out-<n>.json yazılır: {"<id>": {"n": "...", "d": "...", "w": "..."}} ya da {"<id>": {"n": "..."}} ...
python3 scripts/product_texts.py merge /tmp/texts                      # denetler ve kaydeder
```

Sıra `export_static.py` tarafından yazılır (`app/data/product_queue.json`): önce liste
sayfalarında en üstte çıkan ürünler, sonra diğer tüm ürünler, en hediyelik olan önce.
Mağaza ürünün adını değiştirirse metin yeniden yazılır. `merge` çok kısa/uzun, bağlantı
içeren ya da mağazanın cümlesini kopyalayan metni reddeder.

### Partner mağazalar (kişiye özel hediyeler)

Feed'i olmayan, Instagram'dan satan mağazaların ürünleri elle eklenir: her mağaza için
`content/partners/<ad>.json` (Instagram profili, gösterileceği ülkeler, dillere göre başlık
ve metinler, ürünler: Instagram gönderi kodu, başlık, açıklama, kategori ve etiketler, arama
kelimeleri) ve fotoğraflar `content/partners/<ad>/img/<kod>.jpg`. Yeni bir Instagram mağazası
eklemek için bu iki şey yeter. `scripts/partners.py` bunlardan şunları üretir:

* ülkenin ana sayfasında "kişiye özel hediyeler" banner'ı (kendi çizimimizle);
* banner'ın götürdüğü sayfa: `/de/personalisierte-geschenke/`, `/nl/gepersonaliseerde-cadeaus/`,
  `/be/gepersonaliseerde-cadeaus/` (mağaza başına bir bölüm; Instagram'dan paylaşılacak sayfa,
  og:image ilk ürünün fotoğrafı; site haritasında);
* `data.json`'daki ürünler: uygulama bir aramaya uyanları (seçilen kategori, seçim yapılan her
  özellik, yazılan kelime) ilk sayfanın en üstüne koyar.

Her ürün bağlantısı yeni sekmede Instagram gönderisini açar; ürünlerin fiyatı ve bizde sayfası
yoktur. Şu an: Gift Press (@giftpress.de), yalnızca DE, NL ve BE.

### Sipariş ve ödeme (kişiye özel hediyeler)

Partner ürünlerinin kendi sayfası vardır (`/de/personalisierte-geschenke/<ürün>/`): fotoğraf,
bizim yazdığımız başlık ve açıklama (`h1`, `long`), tasarım (müşteri **yazı** ya da **resim**
seçer; `web/shop.js`) ve iki sipariş yolu: Instagram mesajı ya da PayPal.

* **Boş ürünler** (`content/partners/studio.json`, `"own": true`): tişört (renk ve beden seçilir), beyaz kupa,
  beyaz termos ve bez çanta. Her ürünün `base` alanı vardır: bizim çizimimiz (`art`, içinde `{color}`), baskı
  alanı (`area`, 600x600 birimde), renkler ve bedenler. Sayfada fotoğraf yerine bir tuval durur: müşterinin
  resmi ya da yazısı ürünün üzerinde görünür, sürüklenir ve büyütülüp küçültülür. "Hintergrund entfernen"
  resmin kenarına bağlı düz zemini siler (kenardan taşma; fotoğraflardaki karışık zeminler için değildir).
  Siparişle birlikte basılacak resim (zemin silindiyse şeffaf PNG), müşterinin gördüğü ürün görüntüsü
  (`mockup`) ve seçenekler (`options`: renk, beden, yazı rengi) saklanır; panel hepsini gösterir.
  Liste görselleri: `python scripts/studio_images.py` (Chrome ve `sips` ister; sonuç depoda durur).
* `functions/api/shop/` (ortak kod `shop/lib.js`): `config` (fiyatlar, PayPal client id),
  `upload` (müşterinin resmi, KV `UPLOADS`, en çok 6 MB, 60 gün; ödeme kalıcı yapar),
  `order` (siparişi tasarımıyla D1'e yazar, PayPal siparişini **panelde belirlenen fiyatla**
  sunucuda açar), `capture` (ödemeyi alır; PayPal COMPLETED ve tutar doğruysa `paid`).
  Alıcı adı, e-posta ve teslimat adresi ödemeden sonra PayPal'dan gelir.
* Veritabanı: D1 `giftdetect-shop` (`shop/schema.sql`: `orders`, `settings`). Bağlantılar
  `wrangler.toml` içinde. Varsayılan fiyat 20 €, kargo 0 €; panelden değişir.
* Gizli değerler depoda yoktur, sahibi şu komutlarla girer:
  `npx wrangler pages secret put PAYPAL_SECRET --project-name giftdetect` ve
  `npx wrangler pages secret put PANEL_PASSWORD --project-name giftdetect-panel`.
  PayPal client id gizli değildir: `wrangler.toml` `[vars] PAYPAL_CLIENT_ID`. İkisi de yokken
  sayfa yalnızca Instagram düğmesini ve "yakında" notunu gösterir.
* Panel: `panel/` ayrı bir Pages projesidir (`giftdetect-panel`, panel.giftdetect.com): siparişler
  (tasarım yazısı/resmi, adres, durum, not) ve fiyatlar. Yayın: `panel/` klasöründe
  `npx wrangler pages deploy public --project-name giftdetect-panel --branch main`.
* Yasal sayfalar: `content/legal/` (taslak; `seller.json` dolana kadar yer tutuculu ve noindex).

### Arama motorları için sayfalar

Kendi metnimiz olmayan ürün sayfaları (`/p/<id>/`) mağazaların metinlerini tekrarlar; bu
yüzden dizine alınmaz (ana sayfanın HTML'i ile açılırlar, site haritasında yoklar). Bulunmasını
istediğimiz sayfaları `scripts/list_pages.py` üretir:

* `/<ülke>/` (ör. `/de/`, `/gb/`): ülkenin kendi dilinde ana sayfası; `/` ziyaretçinin
  ülkesini algılayan sayfa olarak kalır (hreflang `x-default`).
* `/<ülke>/<hediye>/<liste>/` (ör. `/de/geschenke/fuer-papa/`): sabit bir aramanın sonucu.
  Giriş metni, gerçek veriden bir satır (kaç ürün, kaç mağaza, fiyat aralığı) ve ilk 36 ürün
  HTML'in içindedir; tarayıcıda sayfa, filtreleri seçili normal hediye aramasıdır.
* `/<ülke>/<hediye>/<liste>/<fiyat-altı>/`: aynı liste, fiyat tavanıyla.

Bir liste, o ülkede aramaya iyi uyan (eşleşme ≥ %70) en az 12 ürün varsa yazılır. Listeler
`LISTS` içinde, metinleri `content/lists/<dil>.json` dosyalarındadır (bkz. oradaki
README). Hepsi `sitemap-pages.xml` içinde hreflang alternatifleriyle listelenir. Stil ve
betikler artık her sayfaya gömülmez; `dist/assets/app.<hash>.css|js` olarak bir kez yazılır.

### Blog

`https://giftdetect.com/blog/<dil>/` 20 hediye rehberini 12 dilde listeler (en, de, nl, fr, pl,
it, es, sv, fi, da, pt-BR, ro: sitedeki ülkelerin dilleri). Yazılar
`content/blog/<dil>/<id>.md` dosyalarıdır (biçim: `content/blog/README.md`); `id` her dilde
aynıdır, adres dilin kendi `slug`'ını kullanır (`/blog/de/geschenke-fuer-papa/`).
`scripts/export_static.py` → `scripts/blog_pages.py` her yazıyı statik sayfa olarak üretir:

* Sayfanın üstünde sitenin hediye arama çubuğu durur; arama sonuçları makalenin üstünde açılır.
  Ülke, ziyaretçinin ülkesi o dili konuşuyorsa odur, değilse dilin ana ülkesi (pt → BR).
* Yazıdaki `[[search occasion=christmas max=25 | …]]` düğmeleri aramayı o filtrelerle çalıştırır;
  aynı bağlantı (`/?occasion=christmas&max=25`) ana sayfada da aramayı açar.
* SEO: başlık, açıklama, canonical, dil alternatifleri (hreflang + x-default), Open Graph,
  BlogPosting + BreadcrumbList (+ SSS'li yazılarda FAQPage) JSON-LD, `sitemap-blog.xml`
  (sitemap.xml dizininde). `/blog/` tarayıcı diline yönlendiren dil sayfasıdır (noindex).
* Üst menüde **Blog** bağlantısı ziyaretçinin dilindeki listeye gider.
* `tests/test_blog.py` her dilde aynı yazıların, aynı filtrelerin ve bağlantıların olduğunu denetler
  (yalnızca `max=` para birimine göre değişir).

### Anasayfa vitrini

Ülke anasayfalarında (`/de/`, `/gb/` ...) ve ülkeyi kendisi bulan `/` sayfasında arama çubuğunun altında
bir vitrin durur (`scripts/list_pages.py` içindeki `showcase()`):

* **Büyük afiş:** o ülkede sıradaki tarihli özel gün (Noel, Sevgililer Günü, Anneler/Babalar Günü) ve o
  günün hediye listesine bağlantı; listenin ilk dört ürün görseliyle.
* **Kutular:** o özel günün blog rehberi, ayın burcu için hediye rehberi, her hafta değişen bir
  "dünyadan" yazısı ve bütçe listesi (ör. "50 € altı Noel hediyeleri").
* **Blogdan yeniler:** tarihi en yeni dört yazı, sayfanın en altında.

Vitrin derleme sırasında üretilir; haftalık görev her pazartesi yeniden derlediği için özel gün, burç ve
yeni yazılar kendiliğinden güncellenir. `/` sayfası ziyaretçinin ülkesinin vitrinini `dist/home/<cc>.html`
dosyasından yükler.

Fotoğrafı olmayan yazıların ve kutuların kapağı emoji değil, kendi çizimimizdir (`scripts/art.py`: hediye
kutusu, ağaç, pasta, burç takımyıldızları ...; yeni bir yazı motifini `art:` alanıyla seçer).

Haftalık görev her hafta iki **haber yazısı** yazar: hediye ve hediye alışverişiyle ilgili gerçek, güncel
haberleri web'de araştırır, en az iki bağımsız kaynakla doğrular, kendi cümleleriyle yeniden yazar ve 12
dile çevirir (`content/blog/WRITING.md`, `kind: news`). Kaynaklar yazının altında listelenir; resim yalnızca
Wikimedia Commons'tan, lisansı denetlenerek alınır (`scripts/blog_image.py`). Blog ana sayfası haberleri en
üstte ayrı bir grupta gösterir.
Yetişkin ürünleri ingest sırasında ve motor yüklenirken süzülür; tek tek ürünleri siteden çıkarmak için
`content/blocked.json` (ürün id listesi) kullanılır.

## Gerçek ürünleri bağlama

1. `.env.example` → `.env`; affiliate kimliklerini doldur. `.env` uygulama ve
   script'ler tarafından otomatik okunur (gerçek ortam değişkenleri önceliklidir).
   Kimlik yoksa link düz mağaza linki olarak çalışır (site bozulmaz, sadece
   komisyon izlenmez).
2. Kaynaklar:
   * **Amazon**: `AMAZON_ACCESS_KEY`, `AMAZON_SECRET_KEY`, `AMAZON_TAG_<CC>` (PA-API için
     her pazarda onaylı Associates hesabı gerekir).
   * **Awin**: Create-a-Feed'de şu sütunları seç: product_name, description, aw_deep_link,
     aw_product_id, merchant_id/merchant_name, search_price, rrp_price, currency,
     merchant_image_url, large_image, alternate_image(_two/_three/_four),
     merchant_category, merchant_product_category_path, product_type, brand_name,
     keywords, colour, condition, product_model, dimensions, specifications,
     delivery_cost, promotional_text, product_short_description. "manual download URL" → ülke başına tek birleşik feed için
     `AWIN_FEED_ALL_DE` (boşlukla ayrılmış birden çok URL olabilir: bir Awin formatlı
     Create-a-Feed URL'si + yalnızca Google formatı sunan mağazaların feed URL'leri;
     Feed List: Toolbox → Create-a-Feed → "Feed List Download".
     Satırlar feed'deki merchant_id / advertiser_id sütunuyla mağazalara ayrılır;
     config'de olmayan reklamverenler `awin_<mid>` olarak, feed'deki adıyla gösterilir) ya da
     mağaza başına `AWIN_FEED_<merchant_id>` (ör. `AWIN_FEED_otto`). Feed akışla okunur
     (gzip desteklenir); yüz binlerce satırlık birleşik feed'lerde her reklamverenden en
     fazla `INGEST_LIMIT` (varsayılan 500) ürün rastgele örneklenir, metninde
     "Geschenk/gift/cadeau/hediye" geçenler önceliklidir. Böylece katalog tek bir
     ofis-malzemesi mağazasıyla dolmaz. Çok mağazalı ülkelerde limit düşürülür (US 60, GB 120,
     DE 270), çünkü tarayıcı ülkenin `items-<CC>.json` dosyasını bütün olarak indirir.
     Aynı reklamveren birden çok ülkede satabildiği için yeni ülkelerde ürün kimliğine
     ülke de girer (`awin.py: external_id`); DE/NL/FR/US/TR eski kimliklerini korur.
   * **CSV / Google Shopping feed**: `feeds/<CC>/<merchant_id>.csv` (ör.
     `feeds/TR/trendyol.csv`, `feeds/NL/bol.csv`). Sütun adları gevşek eşlenir
     (title/name/ürün adı, description/açıklama, price/fiyat, link, image).
3. `python3 scripts/ingest.py TR DE` → ürünler çekilir, text-mining modeliyle
   etiketlenir, kataloğa eklenir. `--fresh` ülkelerin eski feed ürünlerini önce siler
   (kurallar değişince bugünkü kurallara uymayanlar böyle çıkar; seed/elle etiketli kalır). Sunucuyu yeniden başlat. (Almanya feed'i: 170 bin
   satır, 22 reklamveren → ~50 saniyede ~6.300 ürün.)
4. Daha iyi model için: ingest edilen ürünlerden bazılarını elle düzeltip
   `"source": "manual"` yap, `python3 -m app.ml.train` ile yeniden eğit.

Seed ürünler mağazanın gerçek arama sayfasına (affiliate parametresiyle) yönlendirir;
böylece feed bağlanmadan da tıklamalar para kazandırır.

## Yayın (giftdetect.com, Cloudflare Pages)

Canlı site sunucusuz statik sürümdür: sıralama tarayıcıda yapılır, veri `data.json`
olarak gelir (6 bin ürün ≈ 7 MB, sıkıştırılmış ≈ 1 MB). Sunucu sürümüyle aynı kurallar
(resim doğrulama ingest'te, tekrar önleme ve yakın-kopya testi tarayıcıda, hediyelik
puanı, mağaza kotası, yaklaşan gün şeridi, `/p/{id}` ürün sayfaları `_redirects` ile).

```bash
python3 scripts/ingest.py DE && python3 -m app.ml.train   # yeni feed sonrası
python3 scripts/export_static.py dist                      # dist/: index.html, data.json, items-<CC>.json, _redirects, _headers, assets/, ülke ve liste sayfaları, blog, sitemap.xml (sitemap-pages.xml + sitemap-blog.xml)
npx wrangler@4 pages deploy dist --project-name giftdetect --branch main   # giftfinder/ içinden: functions/ da yüklenir
```

İlk kurulum: `npx wrangler@4 login`, `npx wrangler@4 pages project create giftdetect
--production-branch main --force` (Pages projesi; `--force` yalnızca ilk kez), Pages
projesine özel alan adı (giftdetect.com, www) ve DNS'te `CNAME @ -> giftdetect.pages.dev`
(proxy açık). Önizleme adresi: https://giftdetect.pages.dev

### Otomatik yayın (GitHub Actions)

`.github/workflows/giftdetect-deploy.yml` yayını tek bir bilgisayardan bağımsız kılar:

| Tetik | Ne yapar |
|---|---|
| Her gün 03:17 UTC | feed'leri yeniden çeker → etiketler → eğitir → üretir → yayınlar |
| `main`'e push (`giftfinder/**`) | son çalışmanın kataloğuyla yeniden üretir → yayınlar |
| Elle (Actions → *giftdetect: build and deploy* → Run workflow) | "feed'leri çek" ve "yayınla" kutuları seçilebilir |

Bir kerelik kurulum, repo → Settings → Secrets and variables → Actions:

* `GIFTDETECT_ENV`: `giftfinder/.env` dosyasının tüm içeriği (AWIN_AFFILIATE_ID,
  AWIN_FEED_ALL_<CC> …). Değerler loglarda maskelenir.
* `CLOUDFLARE_API_TOKEN`: Cloudflare → My Profile → API Tokens → Create Token →
  "Cloudflare Pages: Edit" izni.
* `CLOUDFLARE_ACCOUNT_ID`: Cloudflare panelinde Workers & Pages sayfasının sağındaki Account ID.
* İsteğe bağlı değişkenler (Variables): `INGEST_LIMITS` (varsayılan `US=60 GB=120 DE=270`,
  diğer ülkeler 500) ve `MIN_PRODUCTS` (varsayılan 3000).

Güvenlik ağları: bir ülkenin feed'i çökerse ya da ürün sayısı yarıdan aza düşerse o ülkenin
eski ürünleri korunur (`scripts/ci_ingest.py`); üretilen site eksikse ya da gerçek ürün sayısı
`MIN_PRODUCTS` altındaysa yayın yapılmaz (`scripts/check_dist.py`). Katalog ve model git'te
değil, Actions önbelleğinde taşınır; elle `"source": "manual"` yapılan ürünler önbellekte
kalır, yalnızca Mac'teki katalogda duranlar bu akışa girmez.

## Analytics

Google Analytics 4 (`GA_MEASUREMENT_ID`, varsayılan G-XN9SC9S3K2; boş = kapalı). `web/analytics.js`
DSGVO için onay bandı gösterir ve gtag'i yalnızca "Erlauben" sonrasında yükler (reklam
çerezi yok, IP anonim); karar localStorage'da, altbilgideki "Cookie-Einstellungen" ile
değiştirilir. Olaylar: `page_view` (/, /search, /p/{id}), `search` (facet'ler + sonuç
sayısı), `view_item`, `shop_click` (affiliate tıklaması; kart ya da ürün sayfasından),
`upcoming_all`, `consent_granted`.

## API

```
GET /api/search?country=TR&gender=female&age=adult&occasion=mothers_day
               &personality=wellness&personality=coffee_tea&price_min=&price_max=
               &sort=relevance|price_asc|price_desc&limit=36&offset=0
GET /api/options?lang=tr      facet etiketleri
GET /api/countries            ülkeler ve mağazalar
GET /api/geo                  ziyaretçinin ülkesi (Cloudflare CF-IPCountry)
GET /go/{id}                  affiliate yönlendirme (tıklama app/data/clicks.jsonl'a yazılır)
GET /api/stats                katalog boyutu + model raporu

Statik demo (sunucusuz, tarayıcı içi sıralama): `python3 scripts/export_static.py giftfinder-static.html`
```
