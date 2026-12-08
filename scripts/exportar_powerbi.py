"""
Exporta as tabelas do modelo do dashboard (Power BI) a partir das views do banco.

Saída em data/processed/powerbi/:
    fato_pedidos.csv          1 linha por pedido (período jan/2017–ago/2018)
    fato_pedido_vendedor.csv  1 linha por (pedido, vendedor)
    dim_estado.csv            UF, nome do estado e região
    dim_vendedor.csv          vendedor, cidade e UF

Uso (depois de scripts/etl.py):
    python scripts/exportar_powerbi.py
"""

from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "processed" / "olist.db"
OUT_DIR = ROOT / "data" / "processed" / "powerbi"

QUERIES = {
    "fato_pedidos": """
        SELECT order_id, order_status, uf_cliente, data_compra, entregue, mesmo_estado,
               qtd_itens, qtd_vendedores, valor_produtos, valor_frete, review_score,
               prazo_prometido_dias, dias_vs_prometido, atrasado,
               dias_aprovacao, dias_postagem, dias_transporte, dias_total,
               postagem_fora_prazo,
               CASE
                   WHEN entregue = 0               THEN NULL
                   WHEN dias_vs_prometido <= 0     THEN '0. No prazo'
                   WHEN dias_vs_prometido <= 3     THEN '1. 1 a 3 dias'
                   WHEN dias_vs_prometido <= 7     THEN '2. 4 a 7 dias'
                   WHEN dias_vs_prometido <= 14    THEN '3. 8 a 14 dias'
                   ELSE                                 '4. 15+ dias'
               END AS faixa_atraso
        FROM vw_fato_pedidos
        WHERE no_periodo = 1
    """,
    "fato_pedido_vendedor": """
        SELECT order_id, seller_id, uf_cliente, data_compra, entregue, atrasado, review_score,
               qtd_itens, valor_produtos, valor_frete, postagem_fora_prazo
        FROM vw_fato_pedido_vendedor
        WHERE no_periodo = 1
    """,
    "dim_estado": "SELECT uf, estado, regiao FROM estados",
    "dim_vendedor": """
        SELECT seller_id, substr(seller_id, 1, 8) AS vendedor, seller_city AS cidade,
               seller_state AS uf
        FROM sellers
    """,
}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    if not DB_PATH.exists():
        sys.exit("Banco não encontrado. Rode antes: python scripts/etl.py")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        for name, query in QUERIES.items():
            df = pd.read_sql_query(query, conn)
            # Colunas inteiras com NULL viram float no pandas (1 -> 1.0); volta para inteiro
            for col in df.select_dtypes("float").columns:
                if (df[col].dropna() % 1 == 0).all():
                    df[col] = df[col].astype("Int64")
            # Separador ';' e vírgula decimal: o Power BI em pt-BR importa sem ajustes
            df.to_csv(OUT_DIR / f"{name}.csv", index=False, sep=";", decimal=",", encoding="utf-8-sig")
            print(f"{name:<22} {len(df):>8} linhas -> data/processed/powerbi/{name}.csv")


if __name__ == "__main__":
    main()
