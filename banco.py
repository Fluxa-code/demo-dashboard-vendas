"""
Camada SQL (SQLite) da Loja Aurora (dados FICTÍCIOS).

    python banco.py           # (re)cria dados/aurora.db a partir dos CSVs
    python banco.py --kpis    # cria o banco e imprime todas as consultas de sql/02_kpis.sql

O dashboard (app.py) chama `garantir_banco()` e lê a view `vw_vendas`.
"""

from __future__ import annotations

import re
import sqlite3
import sys
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).parent
DADOS = RAIZ / "dados"
DB = DADOS / "aurora.db"
SQL_MODELO = RAIZ / "sql" / "01_modelo.sql"
SQL_KPIS = RAIZ / "sql" / "02_kpis.sql"
TABELAS = ["produtos", "canais", "vendedores", "clientes", "pedidos", "itens_pedido", "metas_mensais"]


def criar_banco() -> Path:
    """Carrega os CSVs em um SQLite novo e cria as views de modelagem."""
    if DB.exists():
        DB.unlink()
    with sqlite3.connect(DB) as con:
        for t in TABELAS:
            pd.read_csv(DADOS / f"{t}.csv").to_sql(t, con, index=False)
        con.executescript(SQL_MODELO.read_text(encoding="utf-8"))
    return DB


def garantir_banco() -> Path:
    """Cria o banco só se ele não existir (ou estiver mais velho que os CSVs)."""
    if not DB.exists():
        return criar_banco()
    mais_novo_csv = max((DADOS / f"{t}.csv").stat().st_mtime for t in TABELAS)
    if DB.stat().st_mtime < mais_novo_csv:
        return criar_banco()
    return DB


def consultar(sql: str, params: tuple = ()) -> pd.DataFrame:
    with sqlite3.connect(garantir_banco()) as con:
        return pd.read_sql_query(sql, con, params=params)


def consultas_kpi() -> dict[str, str]:
    """Lê sql/02_kpis.sql e separa os blocos '-- name: xxx'."""
    texto = SQL_KPIS.read_text(encoding="utf-8")
    partes = re.split(r"^-- name:\s*(\w+)\s*$", texto, flags=re.MULTILINE)
    return {partes[i]: partes[i + 1].strip() for i in range(1, len(partes), 2)}


if __name__ == "__main__":
    criar_banco()
    print(f"Banco criado: {DB}")
    if "--kpis" in sys.argv:
        pd.set_option("display.width", 200)
        pd.set_option("display.max_columns", 20)
        pd.set_option("display.max_rows", 200)
        for nome, sql in consultas_kpi().items():
            print(f"\n=== {nome} ===")
            print(consultar(sql).to_string(index=False))
