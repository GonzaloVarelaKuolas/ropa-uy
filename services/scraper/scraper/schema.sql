-- Applied at every start. Safe to run any number of times.

CREATE TABLE IF NOT EXISTS products (
    id             bigserial PRIMARY KEY,
    store_slug     text          NOT NULL,
    external_id    text          NOT NULL,
    title          text          NOT NULL,
    url            text          NOT NULL,
    price          numeric(12,2),
    currency       char(3)       NOT NULL,
    sizes          text[]        NOT NULL DEFAULT '{}',
    in_stock       boolean       NOT NULL,
    image_urls     text[]        NOT NULL DEFAULT '{}',
    vendor         text,
    product_type   text,
    tags           text[]        NOT NULL DEFAULT '{}',
    raw            jsonb         NOT NULL,
    first_seen_at  timestamptz   NOT NULL,
    last_seen_at   timestamptz   NOT NULL,
    removed_at     timestamptz,
    UNIQUE (store_slug, external_id)
);

CREATE TABLE IF NOT EXISTS scrape_runs (
    id             bigserial PRIMARY KEY,
    store_slug     text          NOT NULL,
    started_at     timestamptz   NOT NULL DEFAULT now(),
    finished_at    timestamptz,
    status         text          NOT NULL CHECK (status IN ('running', 'ok', 'failed')),
    products_seen  integer       NOT NULL DEFAULT 0,
    error          text
);

-- ---------------------------------------------------------------- added in 1.0
-- Each step is written so it can run again, and so a database created by the
-- first version is upgraded in place.

-- Who the product is for: men | women | unisex | kids | unknown (scraper/audience.py).
-- NULL means "scraped before this column existed"; the next run fills it.
ALTER TABLE products ADD COLUMN IF NOT EXISTS audience text;

-- Indexes for the website's catalog queries.
CREATE INDEX IF NOT EXISTS products_live_newest_idx ON products (first_seen_at DESC) WHERE removed_at IS NULL;
CREATE INDEX IF NOT EXISTS products_live_price_idx  ON products (price)              WHERE removed_at IS NULL;
CREATE INDEX IF NOT EXISTS products_store_idx       ON products (store_slug);
CREATE INDEX IF NOT EXISTS products_sizes_idx       ON products USING gin (sizes);
CREATE INDEX IF NOT EXISTS scrape_runs_store_idx    ON scrape_runs (store_slug, started_at DESC);

-- Every price or stock change, written by the trigger below, so the scraper's
-- code doesn't have to know about it. The product page shows it.
CREATE TABLE IF NOT EXISTS price_history (
    id           bigserial     PRIMARY KEY,
    product_id   bigint        NOT NULL REFERENCES products (id) ON DELETE CASCADE,
    price        numeric(12,2),
    in_stock     boolean       NOT NULL,
    recorded_at  timestamptz   NOT NULL
);
CREATE INDEX IF NOT EXISTS price_history_product_idx ON price_history (product_id, recorded_at DESC);

CREATE OR REPLACE FUNCTION record_price_change() RETURNS trigger AS $$
BEGIN
    IF TG_OP = 'INSERT'
       OR NEW.price IS DISTINCT FROM OLD.price
       OR NEW.in_stock IS DISTINCT FROM OLD.in_stock THEN
        INSERT INTO price_history (product_id, price, in_stock, recorded_at)
        VALUES (NEW.id, NEW.price, NEW.in_stock, NEW.last_seen_at);
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE TRIGGER products_price_history
    AFTER INSERT OR UPDATE OF price, in_stock ON products
    FOR EACH ROW EXECUTE FUNCTION record_price_change();
