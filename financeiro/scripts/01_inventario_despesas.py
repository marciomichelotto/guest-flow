"""
01_inventario_despesas.py — Fase 1: classifica a origem de cada célula da aba `Despesas`.

Somente leitura sobre a cópia em financeiro/fonte/. Não gera nem corrige valores:
só compara o que está escrito com as abas individuais e identifica a regra que
reproduz o número (cópia, média, deflação).

Saídas em financeiro/docs/ (CSV com ';', UTF-8 com BOM, vazio = NULL):
  01_despesas_celulas.csv  uma linha por mês x série
  01_despesas_resumo.csv   uma linha por série

Uso:  python 01_inventario_despesas.py
"""
from __future__ import annotations

import warnings
from pathlib import Path

import openpyxl
import pandas as pd

warnings.filterwarnings("ignore")

RAIZ = Path(__file__).resolve().parents[1]
FONTE = RAIZ / "fonte" / "Histórico de contas.xlsx"
DOCS = RAIZ / "docs"

MESES = range(1, 13)
TOL = 0.0101  # diferença máxima para dois valores em reais serem "o mesmo"

# série: (coluna na aba Despesas, aba individual, linha de 2009 na aba individual, unidade)
SERIES = {
    "energia_pousada_rs": ("B", "Energia", 5, "R$"),
    "energia_pousada_kwh": ("C", "Energia", 20, "kWh"),
    "energia_kitinete_rs": ("D", "Energia", 48, "R$"),
    "energia_kitinete_kwh": ("E", "Energia", 62, "kWh"),
    "agua_rs": ("F", "Água", 5, "R$"),
    "agua_m3": ("G", "Água", 20, "m3"),
    "salarios_rs": ("H", "Mão de obra", 5, "R$"),
    "telefone_rs": ("I", "Telefone", None, "R$"),  # vem da coluna W (soma das linhas)
    "simples_rs": ("J", "Impostos", 5, "R$"),
    "inss_rs": ("K", "Impostos", 18, "R$"),
}


def numero(v):
    return float(v) if isinstance(v, (int, float)) else None


def le_blocos(wb):
    """{série: {(ano, mes): valor}} das abas individuais (célula vazia = ausente)."""
    blocos, n_linhas_tel = {}, {}
    for serie, (_, aba, linha0, _) in SERIES.items():
        ws = wb[aba]
        dados = {}
        if serie == "telefone_rs":
            for r in range(5, ws.max_row + 1):
                d = ws.cell(r, 17).value  # coluna Q = mês
                if not hasattr(d, "year"):
                    continue
                partes = [numero(ws.cell(r, c).value) for c in range(18, 23)]  # R..V
                partes = [p for p in partes if p]
                if partes:
                    dados[(d.year, d.month)] = round(sum(partes), 2)
                    n_linhas_tel[(d.year, d.month)] = len(partes)
        else:
            for i, ano in enumerate(range(2009, 2017)):
                r = linha0 + i
                assert ws.cell(r, 1).value == ano, f"{aba} linha {r}: esperado {ano}"
                for m in MESES:
                    v = numero(ws.cell(r, m + 1).value)
                    if v is not None:
                        dados[(ano, m)] = v
        blocos[serie] = dados
    return blocos, n_linhas_tel


def estimados_na_aba(serie, dados):
    """Células da própria aba individual cujo valor é uma média das demais."""
    marcas = {}
    if serie == "telefone_rs":  # linha fixa repete valor naturalmente; não se aplica
        return marcas
    for (ano, mes), v in dados.items():
        outros = [x for (a, m), x in dados.items() if m == mes and a != ano]
        if len(outros) >= 2 and abs(v - sum(outros) / len(outros)) <= TOL:
            marcas[(ano, mes)] = "média do mesmo mês nos outros anos"
    for ano in {a for a, _ in dados}:
        linha = {m: x for (a, m), x in dados.items() if a == ano}
        for v in set(linha.values()):
            iguais = [m for m, x in linha.items() if x == v]
            resto = [x for x in linha.values() if x != v]
            if len(iguais) >= 3 and len(resto) >= 3:
                tol = 0.5 if float(v).is_integer() else TOL
                if abs(v - sum(resto) / len(resto)) <= tol:
                    for m in iguais:
                        marcas[(ano, m)] = f"média dos {len(resto)} demais meses do ano"
    return marcas


def marca_estimados(blocos):
    """Aplica estimados_na_aba e propaga para kWh quando a média foi truncada para inteiro."""
    marcas = {s: estimados_na_aba(s, d) for s, d in blocos.items()}
    for chave in list(marcas["energia_pousada_rs"]):
        ano, mes = chave
        v = blocos["energia_pousada_kwh"].get(chave)
        outros = [x for (a, m), x in blocos["energia_pousada_kwh"].items() if m == mes and a != ano]
        if v is not None and len(outros) >= 2 and abs(v - sum(outros) / len(outros)) < 1:
            marcas["energia_pousada_kwh"][chave] = "média do mesmo mês, truncada (R$ do mês também é média)"
    return marcas


def classifica(serie, ano, mes, v, aba, marcas, desp):
    """Devolve (origem_dado, flag_qualidade, regra) de uma célula da aba Despesas."""
    t = aba.get((ano, mes))
    if t is not None:
        if abs(v - t) > TOL:
            return None, "divergente", f"aba individual = {t}"
        if (ano, mes) in marcas:
            return "estimado", "media", marcas[(ano, mes)] + " (já na aba individual)"
        return "real", None, "igual à aba individual"

    inteiro = SERIES[serie][3] in ("kWh", "m3")
    tol = 0.51 if inteiro else TOL
    do_mes = [x for (a, m), x in aba.items() if m == mes]
    if do_mes and abs(v - sum(do_mes) / len(do_mes)) <= TOL:
        return "estimado", "media", "média do mesmo mês nos anos da aba"
    if ano == 2017:
        a, b = desp.get((2015, mes)), desp.get((2016, mes))
        if a is not None and b is not None and abs(a - b) > TOL and abs(v - (a + b) / 2) <= tol:
            return "estimado", "media", "média de 2015 e 2016"
    for outro in (ano - 1, ano - 2, ano + 1):
        o = desp.get((outro, mes))
        if o is not None and abs(v - o) <= TOL and (outro, mes) in aba:
            return "estimado", "copiado", f"repete {mes:02d}/{outro}"
    for outro in (ano - 1, ano - 2):
        o = desp.get((outro, mes))
        if o is not None and abs(v - o) <= TOL:
            return "estimado", "copiado", f"repete {mes:02d}/{outro}"
    ant = desp.get((ano, mes - 1))
    if ano == 2017 and ant is not None and abs(v - ant) <= TOL:
        return "estimado", "copiado", f"repete {mes - 1:02d}/{ano}"
    if ano in (2007, 2008) or (serie.startswith("agua") and ano == 2009):
        return "estimado", "extrapolado", "sem aba individual; ver fator"
    return None, "nao_identificado", "nenhuma regra reproduz o valor"


def main() -> None:
    wb = openpyxl.load_workbook(FONTE, data_only=True)
    blocos, n_tel = le_blocos(wb)
    todas_marcas = marca_estimados(blocos)
    ws = wb["Despesas"]

    linhas = []
    for serie, (col, aba_nome, _, unidade) in SERIES.items():
        c = openpyxl.utils.column_index_from_string(col)
        desp, celula = {}, {}
        for r in range(2, ws.max_row + 1):
            d, v = ws.cell(r, 1).value, numero(ws.cell(r, c).value)
            if hasattr(d, "year") and v is not None:
                desp[(d.year, d.month)] = v
                celula[(d.year, d.month)] = f"{col}{r}"
        aba = blocos[serie]
        marcas = todas_marcas[serie]
        for (ano, mes), v in sorted(desp.items()):
            origem, flag, regra = classifica(serie, ano, mes, v, aba, marcas, desp)
            fator = None
            if flag == "extrapolado":
                base = (desp.get((2010, mes)) if ano == 2009 else
                        aba.get((2009, mes)) or desp.get((2009, mes)))
                if serie.startswith("agua"):
                    # base da água: média do mês na aba (2007-08) ou 2010 (2009)
                    do_mes = [x for (a, m), x in aba.items() if m == mes]
                    base = desp.get((2010, mes)) if ano == 2009 else sum(do_mes) / len(do_mes)
                fator = round(v / base, 4) if base else None
            linhas.append({
                "competencia_planilha": f"{ano}-{mes:02d}-01", "serie": serie,
                "unidade": unidade, "valor": v, "celula": f"Despesas!{celula[(ano, mes)]}",
                "aba_individual": aba_nome, "valor_aba": aba.get((ano, mes)),
                "origem_dado": origem, "flag_qualidade": flag, "regra": regra,
                "fator_extrapolacao": fator,
                "n_linhas_telefone": n_tel.get((ano, mes)) if serie == "telefone_rs" else None,
            })

    df = pd.DataFrame(linhas)
    df["classe"] = df.flag_qualidade.fillna(df.origem_dado)
    DOCS.mkdir(exist_ok=True)
    df.drop(columns="classe").to_csv(DOCS / "01_despesas_celulas.csv", sep=";", index=False,
                                     encoding="utf-8-sig")

    resumo = df.pivot_table(index="serie", columns="classe", values="valor", aggfunc="size",
                            fill_value=0).reindex(list(SERIES))
    resumo["total"] = resumo.sum(axis=1)
    resumo["pct_real"] = (100 * resumo.get("real", 0) / resumo.total).round(1)
    resumo.to_csv(DOCS / "01_despesas_resumo.csv", sep=";", encoding="utf-8-sig")

    pd.set_option("display.width", 200)
    print("== resumo por série ==\n", resumo.to_string())
    print("\n== real por ano ==")
    df["ano"] = df.competencia_planilha.str[:4]
    print(df.assign(r=df.classe.eq("real")).pivot_table(
        index="serie", columns="ano", values="r", aggfunc="sum").reindex(list(SERIES)).to_string())
    print("\n== estimados já nas abas individuais ==")
    for serie, dados in blocos.items():
        m = todas_marcas[serie]
        if m:
            print(serie, len(m), [f"{a}-{b:02d}={dados[(a, b)]}" for a, b in sorted(m)])
    print("\n== fatores de extrapolação (min / mediana / max) ==")
    e = df[df.fator_extrapolacao.notna()]
    print(e.groupby(["serie", "ano"]).fator_extrapolacao.agg(["count", "min", "median", "max"]).to_string())
    print("\n== divergentes / não identificados ==")
    print(df[df.flag_qualidade.isin(["divergente", "nao_identificado"])]
          [["competencia_planilha", "serie", "valor", "valor_aba", "celula", "regra"]].to_string(index=False))

    print("\n== tarifa implícita energia R$/kWh (mediana, min, max) ==")
    p = df[df.serie.str.startswith("energia_pousada")].pivot_table(
        index="competencia_planilha", columns="serie", values="valor")
    p["tarifa"] = p.energia_pousada_rs / p.energia_pousada_kwh
    reais = df[df.serie.eq("energia_pousada_kwh") & df.classe.eq("real")].competencia_planilha
    print(p.groupby(p.index.str[:4]).tarifa.agg(["median", "min", "max"]).round(3).to_string())
    print("só meses reais:")
    pr = p[p.index.isin(reais)]
    print(pr.groupby(pr.index.str[:4]).tarifa.agg(["count", "median", "min", "max"]).round(3).to_string())
    print(p.loc["2014-10-01":"2015-09-01"].round(3).to_string())

    print("\n== dias de ciclo implícitos (kWh / consumo médio dia) ==")
    en = wb["Energia"]
    dias = []
    for i, ano in enumerate(range(2009, 2017)):
        for mes in MESES:
            kwh, md = numero(en.cell(20 + i, mes + 1).value), numero(en.cell(33 + i, mes + 1).value)
            if kwh and md:
                dias.append((f"{ano}-{mes:02d}", round(kwh / md, 2)))
    s = pd.Series(dict(dias))
    print(s.round(0).value_counts().sort_index().to_string())
    print("fora de 28-33:", s[(s < 27.5) | (s > 33.5)].to_dict())


if __name__ == "__main__":
    main()
