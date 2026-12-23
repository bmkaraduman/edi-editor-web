-- giftdetect-shop (Cloudflare D1): orders of the personalised gifts and what the panel sets.
-- npx wrangler d1 execute giftdetect-shop --remote --file shop/schema.sql
CREATE TABLE IF NOT EXISTS orders (
  id TEXT PRIMARY KEY,            -- our order number, GD-XXXXXXXX
  created INTEGER NOT NULL,       -- unix seconds
  status TEXT NOT NULL,           -- created (PayPal window opened), paid, in_work, shipped, cancelled
  code TEXT NOT NULL,             -- the product (its Instagram post code)
  title TEXT NOT NULL,
  cc TEXT, lang TEXT,
  mode TEXT NOT NULL,             -- text | image
  text TEXT,                      -- the customer's text
  upload TEXT,                    -- key of the customer's picture in the UPLOADS namespace
  note TEXT,                      -- the customer's wishes
  item_cents INTEGER NOT NULL, ship_cents INTEGER NOT NULL, currency TEXT NOT NULL,
  paypal_order TEXT, paypal_capture TEXT,
  payer_name TEXT, payer_email TEXT, ship_to TEXT,     -- from PayPal after the payment (ship_to: JSON)
  paid INTEGER,                   -- unix seconds
  admin_note TEXT,
  mockup TEXT,                    -- blank products: key of the product with the design as the customer saw it
  options TEXT                    -- blank products: JSON {color, size, text_color, background_removed}
);
-- a database made before the blank products needs, once:
--   ALTER TABLE orders ADD COLUMN mockup TEXT;  ALTER TABLE orders ADD COLUMN options TEXT;
CREATE INDEX IF NOT EXISTS orders_created ON orders (created DESC);
CREATE INDEX IF NOT EXISTS orders_paypal ON orders (paypal_order);
-- price:<code> = cents, price:default = cents, shipping = cents
CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);
INSERT OR IGNORE INTO settings (key, value) VALUES ('price:default', '2000'), ('shipping', '0');
