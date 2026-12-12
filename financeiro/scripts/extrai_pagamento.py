"""
extrai_pagamento.py — Fase 4: coluna `Banco` do cadastro → código de pagamento/canal por reserva.

Somente leitura sobre guest-flow-v2/fontes. Grava só nº da reserva, código
normalizado, valor do sinal anotado e arquivo de origem — nada de nome, telefone
ou e-mail.

Precedência entre cópias (mesma regra do consolida_fontes.py do v2): arquivo
salvo durante a operação antes de cópia pós-operação; empate, o maior. Para cada
reserva vale o primeiro arquivo em que o código não está vazio.

Saída: financeiro/data/raw/reserva_pagamento.csv
A tradução código → meio/canal fica no seed dbt `map_codigo_pagamento.csv`.

Uso:  python extrai_pagamento.py
"""
from __future__ import annotations

import datetime as dt
import unicodedata
import warnings
from pathlib import Path

import openpyxl
import pandas as pd

warnings.filterwarnings("ignore")

RAIZ = Path(__file__).resolve().parents[1]
V2 = RAIZ.parent
SAIDA = RAIZ / "data" / "raw" / "reserva_pagamento.csv"
ABAS = ("controle hóspedes", "ctrl hosp")
VAZIOS = {"", "x", "0", "-"}


def norm(v) -> str:
    if v is None:
        return ""
    s = unicodedata.normalize("NFKD", str(v)).encode("ascii", "ignore").decode()
    return " ".join(s.strip().lower().split())


def le_arquivo(caminho: Path) -> pd.DataFrame:
    wb = openpyxl.load_workbook(caminho, read_only=True, data_only=True)
    ws = next((w for w in wb.worksheets if norm(w.title) in {norm(a) for a in ABAS}), None)
    if ws is None:
        return pd.DataFrame()
    linhas = list(ws.iter_rows(values_only=True))
    i_cab = next((i for i, r in enumerate(linhas[:6])
                  if any(norm(c).startswith("check-in") for c in r if c)), None)
    if i_cab is None:
        return pd.DataFrame()
    cab = [norm(c) for c in linhas[i_cab]]
    col = lambda *nomes: next((cab.index(n) for n in nomes if n in cab), None)
    i_bco, i_ci = col("banco", "bco"), next(j for j, c in enumerate(cab) if c.startswith("check-in"))
    i_sinal, i_dr = col("valor/reserva"), col("data/reserva")
    if i_bco is None:
        return pd.DataFrame()
    out = []
    for r in linhas[i_cab + 1:]:
        if not r or not isinstance(r[0], (int, float)) or not isinstance(r[i_ci], dt.datetime):
            continue
        codigo = norm(r[i_bco])
        sinal = r[i_sinal] if i_sinal is not None and isinstance(r[i_sinal], (int, float)) else None
        data_r = r[i_dr] if i_dr is not None and isinstance(r[i_dr], dt.datetime) else None
        out.append({"reserva": int(r[0]),
                    "codigo_bruto": None if codigo in VAZIOS else codigo,
                    "valor_sinal_planilha": sinal if sinal and sinal > 0 else None,
                    "data_reserva_planilha": data_r.date() if data_r else None})
    return pd.DataFrame(out)


def main() -> None:
    cat = pd.read_csv(V2 / "data" / "raw" / "catalogo_fontes.csv")
    cat = cat[cat.arquivo.str.endswith(".xlsx")].sort_values(["pos_operacao", "kb"],
                                                             ascending=[True, False])
    partes = []
    for ordem, a in enumerate(cat.itertuples()):
        df = le_arquivo(V2 / "fontes" / a.arquivo)
        if df.empty:
            continue
        df["arquivo"], df["precedencia"] = a.arquivo, ordem
        partes.append(df)
        print(f"{a.arquivo:40s} pos_operacao={a.pos_operacao!s:5s} linhas={len(df):5d} "
              f"com código={df.codigo_bruto.notna().sum()}")
    tudo = pd.concat(partes, ignore_index=True)
    tudo["tem_codigo"] = tudo.codigo_bruto.notna()
    melhor = (tudo.sort_values(["reserva", "tem_codigo", "precedencia"],
                               ascending=[True, False, True])
              .drop_duplicates("reserva")
              .drop(columns=["tem_codigo", "precedencia"]))
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    melhor.to_csv(SAIDA, sep=";", index=False, encoding="utf-8-sig")
    print(f"\n{len(melhor)} reservas, {melhor.codigo_bruto.notna().sum()} com código")
    print(melhor.codigo_bruto.value_counts().head(40).to_string())


if __name__ == "__main__":
    main()
