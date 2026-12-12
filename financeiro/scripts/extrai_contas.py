"""
extrai_contas.py — Fase 4: planilha de despesas → CSVs brutos da camada financeira.

Lê a CÓPIA em financeiro/fonte/ (nunca o original). Uma linha por célula, sempre
com `fonte_celula` para rastrear até a planilha. Nenhum nome é gravado: os
comentários da folha viram só contagem de pessoas.

Saídas em financeiro/data/raw/:
  despesa_celula.csv          células REAIS das abas individuais (inclui 13º, rescisão,
                              telefone por linha, kitinetes, consumo/dia)
  despesa_preenchida.csv      células da aba Despesas que NÃO são reais
                              (cópia, média, extrapolação) — destino: fato_custo_estimado
  despesas_consolidado.csv    aba Despesas inteira, para o teste de reconciliação
  funcionarios_mes.csv        nº de pessoas citadas nos comentários da folha, por mês

A classificação de cada célula reaproveita as regras de 01_inventario_despesas.py.

Uso:  python extrai_contas.py
"""
from __future__ import annotations

import importlib.util
import re
import sys
import warnings
from pathlib import Path

import openpyxl
import pandas as pd

warnings.filterwarnings("ignore")
sys.dont_write_bytecode = True

RAIZ = Path(__file__).resolve().parents[1]
FONTE = RAIZ / "fonte" / "Histórico de contas.xlsx"
SAIDA = RAIZ / "data" / "raw"

_spec = importlib.util.spec_from_file_location(
    "inv", Path(__file__).with_name("01_inventario_despesas.py"))
inv = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(inv)

# série: (aba, linha de 2009, unidade, conta, centro de custo, fornecedor)
BLOCOS = {
    "energia_pousada_rs":       ("Energia", 5, "R$", "5.1.01", "pousada", "energia"),
    "energia_pousada_kwh":      ("Energia", 20, "kWh", "5.1.01", "pousada", "energia"),
    "energia_pousada_kwh_dia":  ("Energia", 33, "kWh/dia", "5.1.01", "pousada", "energia"),
    "energia_kitinete_rs":      ("Energia", 48, "R$", "5.1.01", "kitinetes", "energia"),
    "energia_kitinete_kwh":     ("Energia", 62, "kWh", "5.1.01", "kitinetes", "energia"),
    "energia_kitinete_kwh_dia": ("Energia", 75, "kWh/dia", "5.1.01", "kitinetes", "energia"),
    "agua_rs":                  ("Água", 5, "R$", "5.1.02", "pousada", "agua"),
    "agua_m3":                  ("Água", 20, "m3", "5.1.02", "pousada", "agua"),
    "salarios_rs":              ("Mão de obra", 5, "R$", "5.2.01", "pousada", None),
    "decimo_terceiro_rs":       ("Mão de obra", 18, "R$", "5.2.02", "pousada", None),
    "rescisao_rs":              ("Mão de obra", 31, "R$", "5.2.03", "pousada", None),
    "telefone_linha_1_rs":      ("Telefone", 5, "R$", "5.3.01", "pousada", "telefone_linha_1"),
    "telefone_linha_2_rs":      ("Telefone", 18, "R$", "5.3.01", "pousada", "telefone_linha_2"),
    "telefone_linha_3_rs":      ("Telefone", 31, "R$", "5.3.01", "pousada", "telefone_linha_3"),
    "telefone_embratel_rs":     ("Telefone", 44, "R$", "5.3.01", "pousada", "telefone_embratel"),
    "telefone_intelig_rs":      ("Telefone", 57, "R$", "5.3.01", "pousada", "telefone_intelig"),
    "simples_rs":               ("Impostos", 5, "R$", "4.9.01", "pousada", None),
    "inss_rs":                  ("Impostos", 18, "R$", "5.2.04", "pousada", None),
}

# aba Despesas: coluna → (série, conta, centro, unidade)
DESPESAS = {
    "B": ("energia_pousada_rs", "5.1.01", "pousada", "R$"),
    "C": ("energia_pousada_kwh", "5.1.01", "pousada", "kWh"),
    "D": ("energia_kitinete_rs", "5.1.01", "kitinetes", "R$"),
    "E": ("energia_kitinete_kwh", "5.1.01", "kitinetes", "kWh"),
    "F": ("agua_rs", "5.1.02", "pousada", "R$"),
    "G": ("agua_m3", "5.1.02", "pousada", "m3"),
    "H": ("salarios_rs", "5.2.01", "pousada", "R$"),
    "I": ("telefone_rs", "5.3.01", "pousada", "R$"),
    "J": ("simples_rs", "4.9.01", "pousada", "R$"),
    "K": ("inss_rs", "5.2.04", "pousada", "R$"),
}

# Flags decididas com o proprietário (01b_decisoes.md). (série-prefixo, mês) → flag
FLAGS = {
    # contas de jan-abr/2010 medem dez/2009-mar/2010, quando estavam alugadas fora da pousada
    **{("energia_kitinete", f"2010-{m:02d}"): "fora_da_operacao" for m in (1, 2, 3, 4)},
    ("agua", "2015-01"): "evento_obra",
    ("energia_pousada", "2015-02"): "evento_obra",
    ("energia_pousada", "2015-03"): "evento_obra",
    ("salarios", "2015-03"): "suspeito",   # valor da célula diverge do comentário da planilha
}


def flag(serie: str, mes: str) -> str | None:
    return next((f for (pre, m), f in FLAGS.items() if serie.startswith(pre) and m == mes), None)


def main() -> None:
    SAIDA.mkdir(parents=True, exist_ok=True)
    wb = openpyxl.load_workbook(FONTE, data_only=True)
    blocos, _ = inv.le_blocos(wb)
    marcas = inv.marca_estimados(blocos)

    # ---- 1. células reais das abas individuais ---------------------------------
    reais = []
    for serie, (aba, linha0, unidade, conta, centro, fornecedor) in BLOCOS.items():
        ws = wb[aba]
        for i, ano in enumerate(range(2009, 2017)):
            r = linha0 + i
            assert ws.cell(r, 1).value == ano, f"{aba}!A{r} deveria ser {ano}"
            for mes in range(1, 13):
                c = ws.cell(r, mes + 1)
                if not isinstance(c.value, (int, float)):
                    continue
                if serie.endswith("kwh_dia") and c.value == 0:
                    continue
                if (ano, mes) in marcas.get(serie, {}):
                    continue  # média digitada na aba: vai para a parte preenchida
                m = f"{ano}-{mes:02d}"
                reais.append({
                    "serie": serie, "conta_codigo": conta, "centro_custo": centro,
                    "fornecedor": fornecedor, "unidade": unidade,
                    "mes_conta": f"{m}-01", "valor": round(float(c.value), 2),
                    "fonte_celula": f"{aba}!{c.coordinate}",
                    "origem_dado": "real", "flag_qualidade": flag(serie, m),
                })
    reais = pd.DataFrame(reais)

    # ---- 2. aba Despesas: consolidado + o que não é real ---------------------------
    ws = wb["Despesas"]
    cons, pre = [], []
    for col, (serie, conta, centro, unidade) in DESPESAS.items():
        ci = openpyxl.utils.column_index_from_string(col)
        aba = blocos.get(serie, {})
        desp = {}
        for r in range(2, ws.max_row + 1):
            d, v = ws.cell(r, 1).value, ws.cell(r, ci).value
            if hasattr(d, "year") and isinstance(v, (int, float)):
                desp[(d.year, d.month)] = float(v)
        for (ano, mes), v in sorted(desp.items()):
            linha = next(r for r in range(2, ws.max_row + 1)
                         if getattr(ws.cell(r, 1).value, "year", None) == ano
                         and ws.cell(r, 1).value.month == mes)
            celula = f"Despesas!{col}{linha}"
            cons.append({"serie": serie, "mes_conta": f"{ano}-{mes:02d}-01",
                         "valor": round(v, 2), "fonte_celula": celula})
            if serie in inv.SERIES:
                origem, fq, regra = inv.classifica(serie, ano, mes, v, aba,
                                                   marcas.get(serie, {}), desp)
            else:
                origem, fq, regra = "real", None, ""
            if origem == "real":
                continue
            pre.append({
                "serie": serie, "conta_codigo": conta, "centro_custo": centro,
                "unidade": unidade, "mes_conta": f"{ano}-{mes:02d}-01",
                "valor": round(v, 2), "fonte_celula": celula,
                "origem_dado": "estimado", "flag_qualidade": fq,
                "metodo": {"copiado": "planilha_copia", "media": "planilha_media",
                           "extrapolado": "planilha_extrapolacao"}.get(fq, "planilha_outro"),
                "regra": regra,
            })

    # ---- 3. folha: nº de pessoas por mês (sem nomes) -----------------------------
    sem_val = openpyxl.load_workbook(FONTE)["Mão de obra"]
    pessoas = []
    for linha in sem_val.iter_rows():
        for c in linha:
            if c.comment and c.row <= 12:
                ano = sem_val.cell(c.row, 1).value
                nomes = {x for x in re.findall(r"[A-ZÀ-Ú][a-zà-úí]+", c.comment.text)
                         if x.lower() not in ("rescisão", "autor")}
                pessoas.append({"mes_conta": f"{ano}-{c.column - 1:02d}-01",
                                "n_pessoas_citadas": len(nomes),
                                "tem_rescisao": "escis" in c.comment.text,
                                "fonte_celula": f"Mão de obra!{c.coordinate}"})

    kw = dict(sep=";", index=False, encoding="utf-8-sig")
    reais.to_csv(SAIDA / "despesa_celula.csv", **kw)
    pd.DataFrame(pre).to_csv(SAIDA / "despesa_preenchida.csv", **kw)
    pd.DataFrame(cons).to_csv(SAIDA / "despesas_consolidado.csv", **kw)
    pd.DataFrame(pessoas).to_csv(SAIDA / "funcionarios_mes.csv", **kw)

    print(f"despesa_celula: {len(reais)} células reais")
    print(reais.groupby(["serie"]).agg(n=("valor", "size"), de=("mes_conta", "min"),
                                       ate=("mes_conta", "max")).to_string())
    print("flags:", reais.flag_qualidade.value_counts().to_dict())
    print(f"despesa_preenchida: {len(pre)} | despesas_consolidado: {len(cons)} | "
          f"funcionarios_mes: {len(pessoas)}")
    print(pd.DataFrame(pre).metodo.value_counts().to_dict())


if __name__ == "__main__":
    main()
