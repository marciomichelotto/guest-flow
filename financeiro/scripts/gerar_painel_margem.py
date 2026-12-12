"""Gera docs/painel_margem_contribuicao.html a partir de marts.mart_margem_contribuicao_mensal.

Rode depois de `dbt run --select mart_margem_contribuicao_mensal` (de dentro de dbt/):
    python scripts/gerar_painel_margem.py
"""
import json
from pathlib import Path

import duckdb

RAIZ = Path(__file__).resolve().parent.parent
BANCO = RAIZ / "dbt" / "financeiro.duckdb"
SAIDA = RAIZ / "docs" / "painel_margem_contribuicao.html"

COLS = ["mes", "ano", "mes_num", "fase_temporada", "cenario", "diarias_total", "pax_noite",
        "receita_hospedagem", "custo_variavel", "custo_fixo", "margem_contribuicao",
        "custo_total", "custo_real", "custo_derivado", "custo_estimado", "fator_correcao_base"]

con = duckdb.connect(str(BANCO), read_only=True)
rows = con.sql(f"""
    select strftime(mes, '%Y-%m') as mes, {', '.join(COLS[1:])}
    from marts.mart_margem_contribuicao_mensal order by cenario, mes
""").fetchall()
dados = [[(round(v, 2) if isinstance(v, float) else v) for v in r] for r in rows]

html = (Path(__file__).parent / "painel_margem_template.html").read_text(encoding="utf-8")
html = html.replace("/*__DADOS__*/", json.dumps({"cols": COLS, "rows": dados}, ensure_ascii=False))
SAIDA.write_text(html, encoding="utf-8")
print(f"OK: {SAIDA} ({len(dados)} linhas)")
