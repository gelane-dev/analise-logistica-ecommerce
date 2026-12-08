-- =====================================================================
-- schema.sql
-- Estrutura do banco analítico (SQLite) carregado por scripts/etl.py.
--
-- Convenções:
--   * Datas ficam como TEXT no formato ISO 'YYYY-MM-DD HH:MM:SS'.
--     O SQLite não tem tipo DATE; os cálculos usam julianday()/date().
--   * Prefixos de CEP são TEXT com 5 dígitos (preserva zeros à esquerda).
--   * Índices criados nas colunas usadas em JOIN e filtros frequentes.
-- =====================================================================

PRAGMA foreign_keys = ON;

DROP VIEW  IF EXISTS vw_fato_pedidos;
DROP TABLE IF EXISTS order_payments;
DROP TABLE IF EXISTS order_reviews;
DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS customers;
DROP TABLE IF EXISTS sellers;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS geolocation;
DROP TABLE IF EXISTS estados;

-- Dimensão de UFs com a região geográfica (IBGE)
CREATE TABLE estados (
    uf      TEXT PRIMARY KEY,
    estado  TEXT NOT NULL,
    regiao  TEXT NOT NULL
);

CREATE TABLE customers (
    customer_id              TEXT PRIMARY KEY,   -- um por pedido
    customer_unique_id       TEXT NOT NULL,      -- cliente real
    customer_zip_code_prefix TEXT,
    customer_city            TEXT,
    customer_state           TEXT REFERENCES estados (uf)
);

CREATE TABLE sellers (
    seller_id              TEXT PRIMARY KEY,
    seller_zip_code_prefix TEXT,
    seller_city            TEXT,
    seller_state           TEXT REFERENCES estados (uf)
);

CREATE TABLE products (
    product_id                 TEXT PRIMARY KEY,
    product_category_name      TEXT NOT NULL,     -- 'sem_categoria' quando ausente
    product_category_name_en   TEXT NOT NULL,
    product_name_length        INTEGER,
    product_description_length INTEGER,
    product_photos_qty         INTEGER,
    product_weight_g           REAL,
    product_length_cm          REAL,
    product_height_cm          REAL,
    product_width_cm           REAL
);

CREATE TABLE orders (
    order_id                      TEXT PRIMARY KEY,
    customer_id                   TEXT NOT NULL REFERENCES customers (customer_id),
    order_status                  TEXT NOT NULL,
    order_purchase_timestamp      TEXT NOT NULL,
    order_approved_at             TEXT,
    order_delivered_carrier_date  TEXT,
    order_delivered_customer_date TEXT,
    order_estimated_delivery_date TEXT NOT NULL
);

CREATE TABLE order_items (
    order_id            TEXT    NOT NULL REFERENCES orders (order_id),
    order_item_id       INTEGER NOT NULL,
    product_id          TEXT    NOT NULL REFERENCES products (product_id),
    seller_id           TEXT    NOT NULL REFERENCES sellers (seller_id),
    shipping_limit_date TEXT    NOT NULL,
    price               REAL    NOT NULL,
    freight_value       REAL    NOT NULL,
    PRIMARY KEY (order_id, order_item_id)
);

-- Uma avaliação por pedido (a mais recente; ver docs/Decisoes)
CREATE TABLE order_reviews (
    review_id               TEXT NOT NULL,
    order_id                TEXT PRIMARY KEY REFERENCES orders (order_id),
    review_score            INTEGER NOT NULL CHECK (review_score BETWEEN 1 AND 5),
    review_comment_title    TEXT,
    review_comment_message  TEXT,
    review_creation_date    TEXT,
    review_answer_timestamp TEXT
);

CREATE TABLE order_payments (
    order_id             TEXT    NOT NULL REFERENCES orders (order_id),
    payment_sequential   INTEGER NOT NULL,
    payment_type         TEXT,
    payment_installments INTEGER,
    payment_value        REAL,
    PRIMARY KEY (order_id, payment_sequential)
);

-- Coordenada média por prefixo de CEP (a base original tem ~1 milhão de linhas repetidas)
CREATE TABLE geolocation (
    zip_code_prefix TEXT PRIMARY KEY,
    lat             REAL,
    lng             REAL,
    city            TEXT,
    state           TEXT
);

CREATE INDEX idx_orders_customer      ON orders (customer_id);
CREATE INDEX idx_orders_status        ON orders (order_status);
CREATE INDEX idx_orders_purchase      ON orders (order_purchase_timestamp);
CREATE INDEX idx_items_product        ON order_items (product_id);
CREATE INDEX idx_items_seller         ON order_items (seller_id);
CREATE INDEX idx_customers_state      ON customers (customer_state);
CREATE INDEX idx_sellers_state        ON sellers (seller_state);
