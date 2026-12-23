# Yasal metinler (taslak)

`de.json` ve `nl.json`: kişiye özel hediyelerin satışı için Impressum, gizlilik, cayma hakkı ve
satış koşulları. `scripts/legal.py` bunlardan `/<ülke>/impressum/`, `/datenschutz/`, `/widerruf/`
ve `/agb/` sayfalarını üretir (yalnızca DE, NL, BE).

**Bunlar taslaktır.** `seller.json` içindeki alanlar (satıcı adı, adres, e-posta, vergi bilgisi)
doldurulana kadar sayfalarda "[…]" yer tutucuları görünür ve sayfalar `noindex` kalır. Metinler
bir hukukçu tarafından yazılmadı; gerçek satıştan önce bir uzmana gösterilmeli.
