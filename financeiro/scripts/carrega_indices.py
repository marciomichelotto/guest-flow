"""
carrega_indices.py — Fase 4: índices externos para corrigir valores no tempo.

  IPCA: número-índice mensal (base dez/1993 = 100), API SIDRA do IBGE, tabela 1737,
        variável 2266. https://apisidra.ibge.gov.br/values/t/1737/n1/all/v/2266/p/<período>
  Salário mínimo nacional: valores fixados em lei/medida provisória, com mês de vigência.

Saída: financeiro/data/raw/indice.csv  (indice; mes; valor; fonte; origem_dado)

Uso:  python carrega_indices.py            (baixa do IBGE)
"""
from __future__ import annotations

import json
import urllib.request
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
SAIDA = RAIZ / "data" / "raw" / "indice.csv"
URL = "https://apisidra.ibge.gov.br/values/t/1737/n1/all/v/2266/p/200601-202212"

# (vigente a partir de, valor em R$, norma)
SALARIO_MINIMO = [
    ("2006-04-01", 350.00, "Lei 11.321/2006"),
    ("2007-04-01", 380.00, "Lei 11.498/2007"),
    ("2008-03-01", 415.00, "Lei 11.709/2008"),
    ("2009-02-01", 465.00, "Lei 11.944/2009"),
    ("2010-01-01", 510.00, "Lei 12.255/2010"),
    ("2011-03-01", 545.00, "Lei 12.382/2011"),
    ("2012-01-01", 622.00, "Decreto 7.655/2011"),
    ("2013-01-01", 678.00, "Decreto 7.872/2012"),
    ("2014-01-01", 724.00, "Decreto 8.166/2013"),
    ("2015-01-01", 788.00, "Decreto 8.381/2014"),
    ("2016-01-01", 880.00, "Decreto 8.618/2015"),
    ("2017-01-01", 937.00, "Decreto 8.948/2016"),
    ("2018-01-01", 954.00, "Decreto 9.255/2017"),
    ("2019-01-01", 998.00, "Decreto 9.661/2019"),
    ("2020-02-01", 1045.00, "MP 919/2020"),
    ("2021-01-01", 1100.00, "MP 1.021/2020"),
    ("2022-01-01", 1212.00, "MP 1.091/2021"),
]


def main() -> None:
    req = urllib.request.Request(URL, headers={"User-Agent": "guest-flow-financeiro/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        dados = json.load(r)[1:]  # 1ª linha é o cabeçalho
    ipca = pd.DataFrame({
        "indice": "ipca",
        "mes": [f"{d['D3C'][:4]}-{d['D3C'][4:]}-01" for d in dados],
        "valor": [float(d["V"]) for d in dados],
        "fonte": "IBGE/SIDRA t1737 v2266 (base dez/1993=100)",
        "origem_dado": "real",
    })
    meses = pd.date_range("2006-01-01", "2022-12-01", freq="MS")
    sm = pd.DataFrame(SALARIO_MINIMO, columns=["vigente", "valor", "fonte"])
    sm["vigente"] = pd.to_datetime(sm.vigente)
    sm = pd.merge_asof(pd.DataFrame({"mes": meses}), sm, left_on="mes", right_on="vigente")
    sm = sm.dropna(subset=["valor"]).assign(indice="salario_minimo", origem_dado="real")
    sm["mes"] = sm.mes.dt.strftime("%Y-%m-%d")
    out = pd.concat([ipca, sm[["indice", "mes", "valor", "fonte", "origem_dado"]]])
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(SAIDA, sep=";", index=False, encoding="utf-8-sig")
    print(out.groupby("indice").agg(n=("mes", "size"), de=("mes", "min"), ate=("mes", "max")))
    i = ipca.set_index("mes").valor
    print("IPCA dez/2016 =", i["2016-12-01"], "| acumulado 2008:",
          round(i["2008-12-01"] / i["2007-12-01"] - 1, 4), "| 2007:",
          round(i["2007-12-01"] / i["2006-12-01"] - 1, 4))


if __name__ == "__main__":
    main()
