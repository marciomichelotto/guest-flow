"""
01_evidencias.py — Fase 1: reproduz as verificações citadas em 01_inventario.md.

Somente leitura. O DuckDB é lido de uma cópia temporária. Só imprime agregados:
nenhum nome, telefone ou e-mail sai na tela (os comentários da folha são apenas
contados).

Blocos:
  A  noites vendidas por mês e origem (mapa x cadastro)
  B  receita e room-nights do v2 x estatística anotada à mão
  C  coluna `Banco` do cadastro-fonte (pagamento/canal) por ano
  D  guest-flow x guest-flow-v2: o que coincide com o dado real
  E  comentários da aba `Mão de obra`

Uso:  python 01_evidencias.py
"""
from __future__ import annotations

import datetime as dt
import re
import shutil
import tempfile
import unicodedata
import warnings
from collections import Counter
from pathlib import Path

import duckdb
import openpyxl
import pandas as pd

warnings.filterwarnings("ignore")

RAIZ = Path(__file__).resolve().parents[1]
PORTFOLIO = RAIZ.parent
V2 = PORTFOLIO / "guest-flow-v2"
V1 = PORTFOLIO / "guest-flow" / "warehouse-powerbi" / "Warehouse" / "CSVs"
ARQUIVO_MORTO = PORTFOLIO.parent / "arquivo-morto" / "pousada-dados-reais-sensiveis"
CONTAS = RAIZ / "fonte" / "Histórico de contas.xlsx"


def norm(v) -> str:
    if v is None or (isinstance(v, float) and pd.isna(v)):
        return ""
    return unicodedata.normalize("NFKD", str(v)).encode("ascii", "ignore").decode().strip().lower()


def planilha(caminho: Path, aba: str) -> list[tuple]:
    wb = openpyxl.load_workbook(caminho, read_only=True, data_only=True)
    ws = next(w for w in wb.worksheets if w.title.lower().startswith(aba.lower()))
    return list(ws.iter_rows(values_only=True))


def marts() -> tuple[pd.DataFrame, pd.DataFrame]:
    with tempfile.TemporaryDirectory() as tmp:
        copia = Path(tmp) / "guest_flow.duckdb"
        shutil.copy2(V2 / "dbt" / "guest_flow.duckdb", copia)
        con = duckdb.connect(str(copia), read_only=True)
        mensal = con.execute(
            "select * from main_marts.mart_ocupacao_mensal order by ano, mes").df()
        origem = con.execute("""
            with n as (
                select data_noite, quarto, 'mapa' o from main.int_noites_mapa
                union all select data_noite, quarto, 'cadastro' from main.int_noites_so_cadastro)
            select year(data_noite) ano, month(data_noite) mes,
                   count(*) filter (where o='mapa') mapa,
                   count(*) filter (where o='cadastro') cadastro
            from n semi join main_staging.stg_inventario_mensal i
              on i.ano=year(n.data_noite) and i.mes=month(n.data_noite) and i.quarto=n.quarto
            group by 1, 2""").df()
        con.close()
    return mensal, origem


def bloco_a(mensal, origem) -> None:
    j = mensal.merge(origem, on=["ano", "mes"], how="left").fillna({"mapa": 0, "cadastro": 0})
    print("\n== A. noites por mês e origem ==")
    print(j[["ano", "mes", "quartos", "disponiveis", "mapa", "cadastro", "ocupacao_pct",
             "receita"]].to_string(index=False))
    print("meses sem nenhuma noite de mapa:", int((j.mapa == 0).sum()), "de", len(j))


def bloco_b(mensal) -> None:
    print("\n== B. v2 x estatística manual (Contas Pousada :: Estatística 2) ==")
    caminho = ARQUIVO_MORTO / "Contas Pousada.xlsx"
    if not caminho.exists():
        print("arquivo não encontrado; bloco pulado")
    else:
        blocos, atual = {}, None
        for r in planilha(caminho, "Estatística 2"):
            a = r[0]
            if isinstance(a, str) and a.strip() not in ("", "Ano", "Média", "Somatória"):
                atual = a.strip()
            if isinstance(a, (int, float)) and 2000 < a < 2030:
                blocos.setdefault(atual, {})[int(a)] = r[1:13]

        def longo(chave, nome):
            return pd.DataFrame(
                [(a, m, v) for a, linha in blocos[chave].items()
                 for m, v in enumerate(linha, 1) if isinstance(v, (int, float))],
                columns=["ano", "mes", nome])

        e = longo("FATURAMENTO", "fat_manual").merge(longo("ROOM NIGHTS", "rn_manual"))
        j = mensal.merge(e, on=["ano", "mes"])
        a = j.groupby("ano")[["receita", "fat_manual", "room_nights_vendidos", "rn_manual"]].sum()
        a["receita_pct"] = 100 * a.receita / a.fat_manual
        a["rn_pct"] = 100 * a.room_nights_vendidos / a.rn_manual
        print(a.round(1).to_string())

    print("\n== B2. v2 x aba Faturamento (fontes/RESERVAS.xlsx), 2006-2011 ==")
    linhas = planilha(V2 / "fontes" / "RESERVAS.xlsx", "Faturamento")
    manual = [(2006 + k, m, v) for m, r in enumerate(linhas[1:13], 1)
              for k, v in enumerate(r[1:7]) if isinstance(v, (int, float))]
    f = pd.DataFrame(manual, columns=["ano", "mes", "fat_manual"])
    g = f.merge(mensal[["ano", "mes", "receita"]], how="left").groupby("ano")[
        ["fat_manual", "receita"]].sum()
    g["receita_pct"] = 100 * g.receita / g.fat_manual
    print(g.round(1).to_string())


def bloco_c() -> None:
    print("\n== C. coluna Banco (fontes/RESERVAS_db2.xlsx) ==")
    linhas = planilha(V2 / "fontes" / "RESERVAS_db2.xlsx", "controle")
    cab = [str(h).strip() if h else "" for h in linhas[1]]
    i_ci, i_bco = cab.index("check-in"), cab.index("Banco")
    conhecidos = {"check-in", "bb", "itau", "caixa", "hsbc", "cc", "cd", "$$", "hu", "trend"}
    dados = []
    for r in linhas[2:]:
        if isinstance(r[i_ci], dt.datetime) and isinstance(r[0], (int, float)):
            v = norm(r[i_bco])
            cat = "(vazio)" if v in ("", "x", "0") else v if v in conhecidos else "(outros)"
            dados.append((r[i_ci].year, cat))
    d = pd.DataFrame(dados, columns=["ano", "categoria"])
    print(d.categoria.value_counts().to_string())
    cob = d.groupby("ano").categoria.agg(
        total="size", preenchido=lambda s: int((s != "(vazio)").sum()))
    cob["pct"] = (100 * cob.preenchido / cob.total).round(0)
    print(cob.to_string())


def bloco_d() -> None:
    print("\n== D. guest-flow x guest-flow-v2 ==")
    ler = lambda n: pd.read_csv(V1 / f"{n}.csv", sep=";", encoding="utf-8-sig", low_memory=False)
    g, h = ler("fato_reserva"), ler("dim_hospede")
    v = pd.read_csv(V2 / "data" / "raw" / "fato_reserva.csv", parse_dates=["check_in", "check_out"])
    vh = pd.read_csv(V2 / "data" / "raw" / "dim_hospede.csv")
    h["chave"] = h.nome_completo.map(norm)
    vh["chave"] = vh.nome.map(norm)
    data = lambda s: pd.to_datetime(s.astype("Int64").astype(str), format="%Y%m%d", errors="coerce")
    g = g.merge(h, on="hospede_id", suffixes=("", "_h"))
    g["ci"], g["co"], g["dr"] = (data(g[c]) for c in
                                 ("data_checkin_id", "data_checkout_id", "data_reserva_id"))
    v = v.merge(vh, on=["reserva", "hospede_id"])
    j = g.merge(v, left_on=["chave", "ci"], right_on=["chave", "check_in"],
                suffixes=("_g", "_v")).drop_duplicates("reserva_id")
    print(f"casam por nome + check-in: {len(j)} de {len(g)} ({100 * len(j) / len(g):.1f}%)")
    pct = lambda s: f"{100 * s.mean():.1f}%"
    um = j[j.n_quartos == 1]
    print("check-out igual:", pct(j.co == j.check_out))
    print("noites iguais (1 quarto):", pct(um.numero_noites == um.diarias_total))
    print("valor das diárias igual (1 quarto):",
          pct((um.valor_total_diarias - um.valor_total).abs() < 1))
    print("total da reserva igual:", pct((j.valor_total_reserva - j.valor_total).abs() < 1))
    m = j.data_reserva.notna()
    print("data da reserva igual:",
          pct(j.dr[m] == pd.to_datetime(j.data_reserva[m], errors="coerce")))
    fone = lambda s: s.fillna("").astype(str).str.replace(r"\D", "", regex=True).str[-8:]
    m = fone(j.tel_1) != ""
    print("telefone igual:", pct(fone(j.telefone)[m] == fone(j.tel_1)[m]))
    m = j.email_v.map(norm) != ""
    print("e-mail igual:", pct(j.email_g.map(norm)[m] == j.email_v.map(norm)[m].str.rstrip(";")))
    m = j.aniversario.notna()
    print("nascimento igual:", pct(
        pd.to_datetime(j.data_nascimento[m], format="%d/%m/%Y", errors="coerce")
        == pd.to_datetime(j.aniversario[m], errors="coerce")))
    for col in ("cidade", "estado"):
        m = j[f"{col}_v"].map(norm) != ""
        print(f"{col} igual:", pct(j[f"{col}_g"].map(norm)[m] == j[f"{col}_v"].map(norm)[m]))

    def unidade_esperada(q):  # numeração "natural": quartos 1-11, K1..K6 = 12..17
        q = str(q)
        return 11 + int(q[1:]) if q.startswith("K") else int(q) if q.isdigit() else None

    um = um.assign(u=um.quartos.map(unidade_esperada))
    print("unidade_id = quarto real:", pct(um.u == um.unidade_id),
          "| unidade_id = quarto real + 1:", pct(um.u + 1 == um.unidade_id))


def bloco_e() -> None:
    print("\n== E. comentários da folha (nomes só contados) ==")
    ws = openpyxl.load_workbook(CONTAS)["Mão de obra"]
    vals = openpyxl.load_workbook(CONTAS, data_only=True)["Mão de obra"]
    nomes: set[str] = set()
    por_celula: Counter = Counter()
    for linha in ws.iter_rows():
        for c in linha:
            if not c.comment:
                continue
            achados = {x for x in re.findall(r"[A-ZÀ-Ú][a-zà-úí]+", c.comment.text)
                       if x.lower() not in ("rescisão", "autor")}
            nomes |= achados
            por_celula[c.coordinate] = len(achados)
            partes = [float(x.replace(".", "").replace(",", "."))
                      for x in re.findall(r"\d{1,3}(?:\.\d{3})*,\d{2}", c.comment.text)]
            extra = ""
            if partes:
                extra = f"| partes {partes} soma {sum(partes):.2f}"
            print(f"{c.coordinate}: {len(achados)} pessoa(s), célula {vals[c.coordinate].value} {extra}")
    print("nomes distintos:", len(nomes))


def main() -> None:
    pd.set_option("display.width", 200)
    mensal, origem = marts()
    bloco_a(mensal, origem)
    bloco_b(mensal)
    bloco_c()
    bloco_d()
    bloco_e()


if __name__ == "__main__":
    main()
