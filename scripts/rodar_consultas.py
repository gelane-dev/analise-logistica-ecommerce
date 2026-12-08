"""
Executa as consultas de análise (sql/01_*.sql ... sql/06_*.sql) no banco
gerado pelo ETL e salva cada resultado em reports/tabelas/ como CSV.

Cada arquivo .sql pode ter várias consultas. Cada uma começa com uma linha:
    -- @nome: <identificador>

Uso (na raiz do projeto, depois de rodar scripts/etl.py):
    python scripts/rodar_consultas.py            # todas
    python scripts/rodar_consultas.py 01 04      # só os arquivos 01 e 04
"""

from __future__ import annotations

import re
import sqlite3
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "processed" / "olist.db"
SQL_DIR = ROOT / "sql"
OUT_DIR = ROOT / "reports" / "tabelas"

MARKER = re.compile(r"^--\s*@nome:\s*(\S+)\s*$", re.MULTILINE)


def parse_queries(sql_text: str) -> list[tuple[str, str]]:
    """Divide o arquivo nos blocos marcados com '-- @nome:'."""
    matches = list(MARKER.finditer(sql_text))
    queries = []
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(sql_text)
        queries.append((m.group(1), sql_text[m.end():end].strip()))
    return queries


def run_file(conn: sqlite3.Connection, path: Path) -> None:
    print(f"\n{'=' * 78}\n{path.name}\n{'=' * 78}")
    for name, query in parse_queries(path.read_text(encoding="utf-8")):
        df = pd.read_sql_query(query, conn)
        out = OUT_DIR / f"{path.stem}__{name}.csv"
        df.to_csv(out, index=False, encoding="utf-8")
        print(f"\n-- {name}  ({len(df)} linhas -> reports/tabelas/{out.name})")
        print(df.head(30).to_string(index=False))


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    if not DB_PATH.exists():
        sys.exit("Banco não encontrado. Rode antes: python scripts/etl.py")
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    prefixes = sys.argv[1:]
    files = sorted(p for p in SQL_DIR.glob("[0-9][0-9]_*.sql")
                   if not prefixes or p.name[:2] in prefixes)

    pd.set_option("display.width", 160)
    with sqlite3.connect(DB_PATH) as conn:
        for path in files:
            run_file(conn, path)


if __name__ == "__main__":
    main()
