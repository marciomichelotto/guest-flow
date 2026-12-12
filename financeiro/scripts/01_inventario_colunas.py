"""
01_inventario_colunas.py — Fase 1: colunas, tipos, nulos, chaves e período das duas pastas.

Somente leitura: lê os CSVs e uma CÓPIA temporária do DuckDB. Nunca escreve nas
pastas dos projetos. Não imprime valores de nenhuma coluna, só metadados; o
intervalo (mín/máx) aparece apenas em colunas de data que não sejam pessoais.

Saída: financeiro/docs/01_anexo_colunas.md

Uso:  python 01_inventario_colunas.py
"""
from __future__ import annotations

import re
import shutil
import tempfile
from pathlib import Path

import duckdb

RAIZ = Path(__file__).resolve().parents[1]
PORTFOLIO = RAIZ.parent
V2 = PORTFOLIO / "guest-flow-v2"
V1 = PORTFOLIO / "guest-flow" / "warehouse-powerbi" / "Warehouse" / "CSVs"
SAIDA = RAIZ / "docs" / "01_anexo_colunas.md"

PESSOAL = re.compile(r"anivers|nascimento", re.I)
DATA = re.compile(r"data|check|primeir|ultim|modificado", re.I)
TABELAS_V1 = [
    "dim_canal_venda", "dim_forma_pagamento", "dim_funcionario", "dim_hospede",
    "dim_produtos", "dim_servico_adicional", "dim_tempo", "dim_unidade_habitacional",
    "fato_consumo_produto", "fato_ocupacao_diaria", "fato_pagamento", "fato_reserva",
    "fato_servico_consumido",
]


def aspas(nome: str) -> str:
    return '"' + nome.replace('"', '""') + '"'


def descreve(con, relacao: str, titulo: str) -> list[str]:
    total = con.execute(f"select count(*) from {relacao}").fetchone()[0]
    cols = con.execute(f"describe select * from {relacao}").fetchall()
    out = [f"### {titulo}", "", f"{total:,} linhas, {len(cols)} colunas".replace(",", "."), "",
           "| coluna | tipo | % nulos | distintos | intervalo (datas) |",
           "|---|---|---:|---:|---|"]
    vazias = []
    for nome, tipo, *_ in cols:
        c = aspas(nome)
        nao_nulos, distintos = con.execute(
            f"select count({c}), count(distinct {c}) from {relacao}").fetchone()
        if total and nao_nulos == 0:
            vazias.append(nome)
            continue
        pct = 100 * (total - nao_nulos) / total if total else 0
        intervalo = ""
        if tipo in ("DATE", "TIMESTAMP") and DATA.search(nome) and not PESSOAL.search(nome):
            mi, ma = con.execute(f"select min({c}), max({c}) from {relacao}").fetchone()
            intervalo = f"{str(mi)[:10]} a {str(ma)[:10]}"
        out.append(f"| {nome} | {tipo} | {pct:.1f} | {distintos} | {intervalo} |")
    if total == 0:
        out.append("| (tabela vazia) | | | | |")
    if vazias:
        out += ["", f"**{len(vazias)} colunas 100% nulas:** " + ", ".join(vazias)]
    return out + [""]


def teste(con, descricao: str, sql: str) -> str:
    return f"| {descricao} | {con.execute(sql).fetchone()[0]} |"


def main() -> None:
    md = ["# Anexo — colunas, tipos e nulos", "",
          "Gerado por `financeiro/scripts/01_inventario_colunas.py`. Tipos inferidos pelo DuckDB.",
          "Nenhum valor de dado é reproduzido.", "", "## guest-flow-v2 — `data/raw/` (dado real)", ""]
    con = duckdb.connect()
    for csv in sorted((V2 / "data" / "raw").glob("*.csv")):
        con.execute(f"create or replace table {csv.stem} as select * from "
                    f"read_csv_auto('{csv.as_posix()}', sample_size=-1)")
        md += descreve(con, csv.stem, csv.name)

    md += ["## Testes de chave (guest-flow-v2)", "", "| teste | linhas que violam |", "|---|---:|",
           teste(con, "fato_reserva.reserva duplicada",
                 "select count(*)-count(distinct reserva) from fato_reserva"),
           teste(con, "estadias.estadia_id duplicada",
                 "select count(*)-count(distinct estadia_id) from estadias"),
           teste(con, "estadias.reserva sem fato_reserva",
                 "select count(*) from estadias where reserva not in (select reserva from fato_reserva)"),
           teste(con, "room_nights.reserva sem fato_reserva",
                 "select count(*) from room_nights where reserva not in (select reserva from fato_reserva)"),
           teste(con, "room_nights: mesma (quarto, noite) repetida",
                 "select count(*)-count(distinct (quarto, data_noite)) from room_nights"),
           teste(con, "inventario_mensal: (ano, mes, quarto) repetido",
                 "select count(*)-count(distinct (ano, mes, quarto)) from inventario_mensal"),
           ""]
    con.close()

    md += ["## guest-flow-v2 — `dbt/guest_flow.duckdb` (staging, intermediate, marts)", ""]
    with tempfile.TemporaryDirectory() as tmp:
        copia = Path(tmp) / "guest_flow.duckdb"
        shutil.copy2(V2 / "dbt" / "guest_flow.duckdb", copia)
        con = duckdb.connect(str(copia), read_only=True)
        tabelas = con.execute(
            "select table_schema, table_name from information_schema.tables "
            "where table_schema <> 'raw' order by 1, 2").fetchall()
        for esquema, nome in tabelas:
            md += descreve(con, f"{aspas(esquema)}.{aspas(nome)}", f"{esquema}.{nome}")
        con.close()

    md += ["## guest-flow — `warehouse-powerbi/Warehouse/CSVs/` (sandbox, majoritariamente simulado)", ""]
    con = duckdb.connect()
    for nome in TABELAS_V1:
        caminho = (V1 / f"{nome}.csv").as_posix()
        con.execute(f"create or replace table {nome} as select * from "
                    f"read_csv_auto('{caminho}', delim=';', header=true, sample_size=-1)")
        md += descreve(con, nome, f"{nome}.csv")
    con.close()

    SAIDA.write_text("\n".join(md), encoding="utf-8")
    print(f"gravado: {SAIDA}  ({len(md)} linhas)")


if __name__ == "__main__":
    main()
