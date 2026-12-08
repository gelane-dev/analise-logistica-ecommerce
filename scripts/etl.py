"""
ETL: CSVs da Olist -> banco SQLite analítico.

Etapas:
    1. extract   - lê os 9 CSVs de data/raw/
    2. transform - tipos, datas, nulos, duplicados, padronização de texto
    3. load      - cria o schema (sql/schema.sql) e insere as tabelas
    4. validate  - checa contagens e integridade referencial
    5. views     - cria as views analíticas (sql/views/*.sql)

Uso (na raiz do projeto):
    python scripts/etl.py
"""

from __future__ import annotations

import logging
import sqlite3
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"
DB_PATH = PROCESSED_DIR / "olist.db"
SCHEMA_PATH = ROOT / "sql" / "schema.sql"
VIEWS_DIR = ROOT / "sql" / "views"

DATE_FMT = "%Y-%m-%d %H:%M:%S"

RAW_FILES = {
    "orders": "olist_orders_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "customers": "olist_customers_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "products": "olist_products_dataset.csv",
    "order_reviews": "olist_order_reviews_dataset.csv",
    "order_payments": "olist_order_payments_dataset.csv",
    "geolocation": "olist_geolocation_dataset.csv",
    "category_translation": "product_category_name_translation.csv",
}

# Categorias que existem em products mas faltam no arquivo de tradução
MISSING_TRANSLATIONS = {
    "pc_gamer": "pc_gamer",
    "portateis_cozinha_e_preparadores_de_alimentos": "portable_kitchen_and_food_preparers",
    "sem_categoria": "uncategorized",
}

ESTADOS = [
    ("AC", "Acre", "Norte"), ("AP", "Amapá", "Norte"), ("AM", "Amazonas", "Norte"),
    ("PA", "Pará", "Norte"), ("RO", "Rondônia", "Norte"), ("RR", "Roraima", "Norte"),
    ("TO", "Tocantins", "Norte"),
    ("AL", "Alagoas", "Nordeste"), ("BA", "Bahia", "Nordeste"), ("CE", "Ceará", "Nordeste"),
    ("MA", "Maranhão", "Nordeste"), ("PB", "Paraíba", "Nordeste"), ("PE", "Pernambuco", "Nordeste"),
    ("PI", "Piauí", "Nordeste"), ("RN", "Rio Grande do Norte", "Nordeste"), ("SE", "Sergipe", "Nordeste"),
    ("DF", "Distrito Federal", "Centro-Oeste"), ("GO", "Goiás", "Centro-Oeste"),
    ("MT", "Mato Grosso", "Centro-Oeste"), ("MS", "Mato Grosso do Sul", "Centro-Oeste"),
    ("ES", "Espírito Santo", "Sudeste"), ("MG", "Minas Gerais", "Sudeste"),
    ("RJ", "Rio de Janeiro", "Sudeste"), ("SP", "São Paulo", "Sudeste"),
    ("PR", "Paraná", "Sul"), ("RS", "Rio Grande do Sul", "Sul"), ("SC", "Santa Catarina", "Sul"),
]

log = logging.getLogger("etl")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def to_datetime(s: pd.Series) -> pd.Series:
    """Converte para datetime; valores inválidos viram NaT (não quebram a carga)."""
    return pd.to_datetime(s, errors="coerce")


def datetime_to_text(df: pd.DataFrame) -> pd.DataFrame:
    """Serializa colunas datetime como texto ISO; NaT vira NULL no banco."""
    df = df.copy()
    for col in df.select_dtypes(include=["datetime64[ns]", "datetime64[us]", "datetime64[s]"]).columns:
        df[col] = df[col].dt.strftime(DATE_FMT).astype(object).where(df[col].notna(), None)
    return df


def clean_text(s: pd.Series) -> pd.Series:
    return s.astype("string").str.strip().str.lower()


def zip_prefix(s: pd.Series) -> pd.Series:
    """O CSV pode perder zeros à esquerda (01001 -> 1001). Padroniza com 5 dígitos."""
    return s.astype("string").str.strip().str.zfill(5)


# ---------------------------------------------------------------------------
# 1. Extract
# ---------------------------------------------------------------------------
def extract() -> dict[str, pd.DataFrame]:
    missing = [f for f in RAW_FILES.values() if not (RAW_DIR / f).exists()]
    if missing:
        log.error("Arquivos ausentes em data/raw/: %s. Veja data/README.md.", missing)
        sys.exit(1)

    zip_cols = {"customer_zip_code_prefix": str, "seller_zip_code_prefix": str,
                "geolocation_zip_code_prefix": str}
    data = {}
    for name, filename in RAW_FILES.items():
        data[name] = pd.read_csv(RAW_DIR / filename, dtype=zip_cols)
        log.info("extract  %-22s %9d linhas", name, len(data[name]))
    return data


# ---------------------------------------------------------------------------
# 2. Transform
# ---------------------------------------------------------------------------
def transform_orders(df: pd.DataFrame) -> pd.DataFrame:
    df = df.drop_duplicates(subset="order_id").copy()
    df["order_status"] = clean_text(df["order_status"])
    for col in ["order_purchase_timestamp", "order_approved_at", "order_delivered_carrier_date",
                "order_delivered_customer_date", "order_estimated_delivery_date"]:
        df[col] = to_datetime(df[col])
    # As inconsistências (ex.: postagem antes da aprovação) são mantidas aqui:
    # o dado bruto é preservado e cada consulta decide como tratá-las.
    return df


def transform_order_items(df: pd.DataFrame) -> pd.DataFrame:
    df = df.drop_duplicates(subset=["order_id", "order_item_id"]).copy()
    df["shipping_limit_date"] = to_datetime(df["shipping_limit_date"])
    return df


def transform_customers(df: pd.DataFrame) -> pd.DataFrame:
    df = df.drop_duplicates(subset="customer_id").copy()
    df["customer_zip_code_prefix"] = zip_prefix(df["customer_zip_code_prefix"])
    df["customer_city"] = clean_text(df["customer_city"])
    df["customer_state"] = df["customer_state"].str.strip().str.upper()
    return df


def transform_sellers(df: pd.DataFrame) -> pd.DataFrame:
    df = df.drop_duplicates(subset="seller_id").copy()
    df["seller_zip_code_prefix"] = zip_prefix(df["seller_zip_code_prefix"])
    df["seller_city"] = clean_text(df["seller_city"])
    df["seller_state"] = df["seller_state"].str.strip().str.upper()
    return df


def transform_products(df: pd.DataFrame, translation: pd.DataFrame) -> pd.DataFrame:
    df = df.drop_duplicates(subset="product_id").copy()
    # Corrige os nomes de coluna com erro de digitação no dataset original
    df = df.rename(columns={"product_name_lenght": "product_name_length",
                            "product_description_lenght": "product_description_length"})
    df["product_category_name"] = clean_text(df["product_category_name"]).fillna("sem_categoria")

    tr = dict(zip(translation["product_category_name"], translation["product_category_name_english"]))
    tr.update(MISSING_TRANSLATIONS)
    df["product_category_name_en"] = df["product_category_name"].map(tr)

    untranslated = df.loc[df["product_category_name_en"].isna(), "product_category_name"].unique()
    if len(untranslated):
        log.warning("Categorias sem tradução: %s", list(untranslated))
        df["product_category_name_en"] = df["product_category_name_en"].fillna(df["product_category_name"])
    return df


def transform_reviews(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["review_creation_date"] = to_datetime(df["review_creation_date"])
    df["review_answer_timestamp"] = to_datetime(df["review_answer_timestamp"])
    # Alguns pedidos têm mais de uma avaliação: fica a mais recente,
    # que representa a opinião final do cliente.
    before = len(df)
    df = (df.sort_values(["order_id", "review_answer_timestamp"])
            .drop_duplicates(subset="order_id", keep="last"))
    log.info("transform order_reviews: %d avaliações duplicadas por pedido removidas", before - len(df))
    return df


def transform_payments(df: pd.DataFrame) -> pd.DataFrame:
    df = df.drop_duplicates(subset=["order_id", "payment_sequential"]).copy()
    df["payment_type"] = clean_text(df["payment_type"])
    return df


def transform_geolocation(df: pd.DataFrame) -> pd.DataFrame:
    """~1 milhão de linhas, com muitas repetidas -> uma linha por prefixo de CEP."""
    df = df.drop_duplicates().copy()
    df["geolocation_zip_code_prefix"] = zip_prefix(df["geolocation_zip_code_prefix"])
    # Descarta coordenadas fora do território brasileiro (erros de cadastro)
    df = df[df["geolocation_lat"].between(-34, 6) & df["geolocation_lng"].between(-74, -34)]
    agg = (df.groupby("geolocation_zip_code_prefix")
             .agg(lat=("geolocation_lat", "median"),
                  lng=("geolocation_lng", "median"),
                  city=("geolocation_city", lambda s: s.mode().iat[0]),
                  state=("geolocation_state", lambda s: s.mode().iat[0]))
             .reset_index()
             .rename(columns={"geolocation_zip_code_prefix": "zip_code_prefix"}))
    return agg


def transform(raw: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    clean = {
        "estados": pd.DataFrame(ESTADOS, columns=["uf", "estado", "regiao"]),
        "customers": transform_customers(raw["customers"]),
        "sellers": transform_sellers(raw["sellers"]),
        "products": transform_products(raw["products"], raw["category_translation"]),
        "orders": transform_orders(raw["orders"]),
        "order_items": transform_order_items(raw["order_items"]),
        "order_reviews": transform_reviews(raw["order_reviews"]),
        "order_payments": transform_payments(raw["order_payments"]),
        "geolocation": transform_geolocation(raw["geolocation"]),
    }
    for name, df in clean.items():
        log.info("transform %-22s %9d linhas", name, len(df))
    return clean


# ---------------------------------------------------------------------------
# 3. Load
# ---------------------------------------------------------------------------
LOAD_ORDER = ["estados", "customers", "sellers", "products", "orders",
              "order_items", "order_reviews", "order_payments", "geolocation"]


def load(clean: dict[str, pd.DataFrame], conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
    for name in LOAD_ORDER:
        table_cols = [r[1] for r in conn.execute(f"PRAGMA table_info({name})")]
        df = datetime_to_text(clean[name])[table_cols]
        df.to_sql(name, conn, if_exists="append", index=False, chunksize=10_000)
        log.info("load     %-22s %9d linhas", name, len(df))
    conn.commit()


# ---------------------------------------------------------------------------
# 4. Validate
# ---------------------------------------------------------------------------
INTEGRITY_CHECKS = {
    "pedidos sem cliente": """
        SELECT COUNT(*) FROM orders o
        LEFT JOIN customers c ON c.customer_id = o.customer_id
        WHERE c.customer_id IS NULL""",
    "itens sem pedido": """
        SELECT COUNT(*) FROM order_items i
        LEFT JOIN orders o ON o.order_id = i.order_id
        WHERE o.order_id IS NULL""",
    "itens sem produto": """
        SELECT COUNT(*) FROM order_items i
        LEFT JOIN products p ON p.product_id = i.product_id
        WHERE p.product_id IS NULL""",
    "itens sem vendedor": """
        SELECT COUNT(*) FROM order_items i
        LEFT JOIN sellers s ON s.seller_id = i.seller_id
        WHERE s.seller_id IS NULL""",
    "clientes com UF inválida": """
        SELECT COUNT(*) FROM customers c
        LEFT JOIN estados e ON e.uf = c.customer_state
        WHERE e.uf IS NULL""",
}


def validate(conn: sqlite3.Connection) -> None:
    problems = 0
    for label, query in INTEGRITY_CHECKS.items():
        n = conn.execute(query).fetchone()[0]
        status = "OK" if n == 0 else "FALHA"
        problems += n
        log.info("validate %-26s %6d  %s", label, n, status)
    fk = conn.execute("PRAGMA foreign_key_check").fetchall()
    log.info("validate %-26s %6d  %s", "foreign_key_check", len(fk), "OK" if not fk else "FALHA")
    if problems or fk:
        log.error("Falha de integridade referencial.")
        sys.exit(1)


# ---------------------------------------------------------------------------
# 5. Views
# ---------------------------------------------------------------------------
def create_views(conn: sqlite3.Connection) -> None:
    for path in sorted(VIEWS_DIR.glob("*.sql")):
        conn.executescript(path.read_text(encoding="utf-8"))
        log.info("view     %s", path.stem)
    conn.commit()


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)-7s %(message)s",
                        datefmt="%H:%M:%S")
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    raw = extract()
    clean = transform(raw)
    with sqlite3.connect(DB_PATH) as conn:
        load(clean, conn)
        validate(conn)
        create_views(conn)
    log.info("Banco gerado: %s", DB_PATH.relative_to(ROOT))


if __name__ == "__main__":
    main()
