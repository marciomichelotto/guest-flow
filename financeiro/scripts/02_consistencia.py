"""
02_consistencia.py — Fase 2: testes de consistência entre despesas reais e hospedagem real.

Somente leitura. Usa:
  - financeiro/docs/01_despesas_celulas.csv   (classe de cada célula da aba Despesas)
  - cópia temporária de guest-flow-v2/dbt/guest_flow.duckdb
  - financeiro/fonte/Histórico de contas.xlsx (só p/ comentários de folha: contados, não lidos)

Saídas em financeiro/docs/ (CSV ';' UTF-8 com BOM, vazio = NULL):
  02_painel_mensal.csv      mês x (consumo, despesa, ocupação, classe, elegibilidade)
  02_regressoes.csv         especificações de fixo x variável
Tudo o mais é impresso para o relatório 02_consistencia.md.

Elegibilidade de um mês para ACHADO (regra única, usada em todos os testes):
  - a série de consumo do mês é `real` (nem cópia, nem média, nem extrapolação);
  - a ocupação do mês vem do mapa: >= 80% das noites são mapa_confirmado.

Uso:  python 02_consistencia.py
"""
from __future__ import annotations

import shutil
import tempfile
import warnings
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import statsmodels.api as sm

warnings.filterwarnings("ignore")
pd.set_option("display.width", 220)
pd.set_option("display.max_rows", 200)

RAIZ = Path(__file__).resolve().parents[1]
V2 = RAIZ.parent
DOCS = RAIZ / "docs"
MIN_MAPA = 0.80


def ocupacao() -> pd.DataFrame:
    """Ocupação mensal real por origem, room-nights por tipo de quarto e pax-noites."""
    with tempfile.TemporaryDirectory() as tmp:
        copia = Path(tmp) / "guest_flow.duckdb"  # as views citam o catálogo pelo nome do arquivo
        shutil.copy2(V2 / "dbt" / "guest_flow.duckdb", copia)
        con = duckdb.connect(str(copia), read_only=True)
        df = con.execute("""
            with noites as (
                select reserva, quarto, data_noite, 'mapa' o from main.int_noites_mapa
                union all
                select reserva, quarto, data_noite, 'cadastro' from main.int_noites_so_cadastro),
            validas as (   -- mesma regra do int_noites_completo: quarto no inventário do mês
                select n.* from noites n semi join main_staging.stg_inventario_mensal i
                  on i.ano = year(n.data_noite) and i.mes = month(n.data_noite) and i.quarto = n.quarto),
            por_mes as (
                select year(data_noite) ano, month(data_noite) mes,
                       count(*) rn,
                       count(*) filter (where o = 'mapa') rn_mapa,
                       count(*) filter (where quarto like 'K%') rn_kit,
                       count(*) filter (where quarto not like 'K%') rn_pousada,
                       count(distinct (quarto, data_noite)) rn_distintas
                from validas group by 1, 2),
            -- pax-noites: pax_total da reserva em cada noite em que ela estava na casa
            res_noite as (select distinct reserva, data_noite,
                                 bool_or(quarto like 'K%') tem_kit
                          from validas group by 1, 2),
            pax as (
                select year(r.data_noite) ano, month(r.data_noite) mes,
                       sum(f.pax_total) pax_noites,
                       sum(f.pax_total) filter (where not r.tem_kit) pax_noites_pousada,
                       count(*) filter (where f.pax_total is null) res_noite_sem_pax,
                       count(*) res_noite
                from res_noite r join main_staging.stg_fato_reserva f using (reserva)
                group by 1, 2),
            inv as (
                select ano, mes,
                       count(distinct quarto) filter (where quarto not like 'K%') quartos_pousada,
                       count(distinct quarto) filter (where quarto like 'K%') quartos_kit
                from main_staging.stg_inventario_mensal group by 1, 2)
            select m.ano, m.mes, m.dias_no_mes, m.disponiveis, m.ocupacao_pct, m.receita,
                   inv.quartos_pousada, inv.quartos_kit,
                   coalesce(p.rn, 0) rn, coalesce(p.rn_mapa, 0) rn_mapa,
                   coalesce(p.rn_kit, 0) rn_kit, coalesce(p.rn_pousada, 0) rn_pousada,
                   coalesce(p.rn_distintas, 0) rn_distintas,
                   x.pax_noites, x.pax_noites_pousada, x.res_noite_sem_pax, x.res_noite
            from main_marts.mart_ocupacao_mensal m
            join inv using (ano, mes)
            left join por_mes p using (ano, mes)
            left join pax x using (ano, mes)
            order by 1, 2""").df()
        con.close()
    df["pct_mapa"] = np.where(df.rn > 0, df.rn_mapa / df.rn.replace(0, np.nan), np.nan)
    df["ocup_mapa"] = df.pct_mapa >= MIN_MAPA
    return df


def despesas() -> pd.DataFrame:
    d = pd.read_csv(DOCS / "01_despesas_celulas.csv", sep=";", encoding="utf-8-sig")
    d["classe"] = d.flag_qualidade.fillna(d.origem_dado)
    d["ano"] = d.competencia_planilha.str[:4].astype(int)
    d["mes"] = d.competencia_planilha.str[5:7].astype(int)
    v = d.pivot_table(index=["ano", "mes"], columns="serie", values="valor")
    c = d.pivot_table(index=["ano", "mes"], columns="serie", values="classe", aggfunc="first")
    c.columns = [f"cl_{x}" for x in c.columns]
    return v.join(c).reset_index()


def ajusta(df: pd.DataFrame, y: str, xs: list[str], nome: str) -> dict:
    d = df.dropna(subset=[y] + xs)
    m = sm.OLS(d[y], sm.add_constant(d[xs], has_constant="add")).fit()
    out = {"especificacao": nome, "y": y, "x": "+".join(xs), "n": int(m.nobs),
           "intercepto": round(m.params["const"], 1), "ep_intercepto": round(m.bse["const"], 1),
           "r2": round(m.rsquared, 3)}
    for x in xs:
        out[f"coef_{x}"] = round(m.params[x], 3)
        out[f"ep_{x}"] = round(m.bse[x], 3)
    out["_modelo"], out["_dados"] = m, d
    return out


def main() -> None:
    o, dsp = ocupacao(), despesas()
    p = o.merge(dsp, on=["ano", "mes"], how="outer").sort_values(["ano", "mes"])
    p["competencia"] = pd.to_datetime(dict(year=p.ano, month=p.mes, day=1))
    for s, cl in [("kwh", "energia_pousada_kwh"), ("m3", "agua_m3")]:
        p[f"eleg_{s}"] = p.ocup_mapa.fillna(False) & p[f"cl_{cl}"].eq("real")
    p["kwh_por_rn"] = p.energia_pousada_kwh / p.rn_pousada.replace(0, np.nan)
    p["m3_por_paxnoite"] = p.agua_m3 / p.pax_noites.replace(0, np.nan)
    p["m3_por_rn"] = p.agua_m3 / p.rn.replace(0, np.nan)
    # defasagem: conta do mês m contra ocupação de m-1 (mês de faturamento x competência)
    for c in ("rn_pousada", "rn", "pax_noites", "ocup_mapa"):
        p[f"{c}_ant"] = p[c].shift(1)
    p["rn_pousada_media2"] = (p.rn_pousada + p.rn_pousada_ant) / 2
    p["pax_noites_media2"] = (p.pax_noites + p.pax_noites_ant) / 2
    p["eleg_kwh_lag"] = p.eleg_kwh & p.ocup_mapa_ant.fillna(False).astype(bool)
    p["eleg_m3_lag"] = p.eleg_m3 & p.ocup_mapa_ant.fillna(False).astype(bool)
    # defasagem de 2 meses e verão (dez-mar) como proxy de clima: não há temperatura no projeto
    p["rn_pousada_ant2"] = p.rn_pousada.shift(2)
    p["pax_noites_ant2"] = p.pax_noites.shift(2)
    p["eleg_kwh_lag2"] = p.eleg_kwh_lag & p.ocup_mapa.shift(2).fillna(False).astype(bool)
    p["eleg_m3_lag2"] = p.eleg_m3_lag & p.ocup_mapa.shift(2).fillna(False).astype(bool)
    p["verao"] = p.mes.isin([1, 2, 3, 4]).astype(int)  # conta de jan-abr = consumo de dez-mar

    cols = ["competencia", "dias_no_mes", "quartos_pousada", "quartos_kit", "disponiveis", "rn",
            "rn_mapa", "pct_mapa", "rn_pousada", "rn_kit", "pax_noites", "ocupacao_pct", "receita",
            "energia_pousada_kwh", "cl_energia_pousada_kwh", "energia_pousada_rs",
            "energia_kitinete_kwh", "agua_m3", "cl_agua_m3", "agua_rs", "salarios_rs",
            "cl_salarios_rs", "simples_rs", "cl_simples_rs", "telefone_rs", "inss_rs",
            "kwh_por_rn", "m3_por_paxnoite", "eleg_kwh", "eleg_m3"]
    saida = p[cols].copy()
    saida["competencia"] = saida.competencia.dt.strftime("%Y-%m-%d")
    saida.to_csv(DOCS / "02_painel_mensal.csv", sep=";", index=False, encoding="utf-8-sig")

    # ---------------- 1. janela comum -------------------------------------------
    print("== 1. janela comum ==")
    q = p[p.ano.between(2007, 2017)]
    print("meses com ocupação de mapa (>=80%):", int(q.ocup_mapa.sum()), "de", len(q))
    for s in ("kwh", "m3"):
        e = q[q[f"eleg_{s}"]]
        print(f"elegíveis {s}: {len(e)}  de {e.competencia.min():%Y-%m} a {e.competencia.max():%Y-%m}")
    t = q.assign(estado=np.select(
        [q.eleg_kwh & q.eleg_m3, q.eleg_kwh, q.eleg_m3,
         ~q.ocup_mapa.fillna(False).astype(bool)],
        ["ambos", "so_energia", "so_agua", "ocupacao_cadastro"], "despesa_nao_real"))
    print(t.pivot_table(index="ano", columns="mes", values="estado", aggfunc="first")
          .replace({"ambos": "A", "so_energia": "E", "so_agua": "W", "ocupacao_cadastro": "c",
                    "despesa_nao_real": "-"}).to_string())

    # ---------------- 2. fev/2015 -------------------------------------------------
    print("\n== 2. fevereiros e vizinhos de fev/2015 ==")
    f = p[(p.mes == 2) & p.ano.between(2009, 2016)]
    print(f[["ano", "dias_no_mes", "quartos_pousada", "rn_pousada", "pct_mapa", "ocupacao_pct",
             "pax_noites", "energia_pousada_kwh", "cl_energia_pousada_kwh", "kwh_por_rn",
             "rn_pousada_ant"]].round(2).to_string(index=False))
    v = p[(p.competencia >= "2014-11-01") & (p.competencia <= "2015-05-01")]
    print(v[["competencia", "quartos_pousada", "rn_pousada", "pct_mapa", "pax_noites",
             "energia_pousada_kwh", "energia_pousada_rs", "kwh_por_rn", "agua_m3"]]
          .round(2).to_string(index=False))

    # ---------------- 3. kitinetes --------------------------------------------------
    print("\n== 3. kitinetes: energia x noites em K1-K6 ==")
    k = p[(p.competencia >= "2009-12-01") & (p.competencia <= "2013-04-01")]
    print(k[["competencia", "quartos_kit", "rn_kit", "pct_mapa", "energia_kitinete_kwh",
             "energia_kitinete_rs"]].round(2).to_string(index=False))
    kk = k[k.energia_kitinete_kwh.notna() & (k.quartos_kit > 0) & k.ocup_mapa]
    rk = ajusta(kk, "energia_kitinete_kwh", ["rn_kit"], "kit: kWh ~ noites K (meses com unidades)")
    print({a: b for a, b in rk.items() if not a.startswith("_")})
    k2 = p.assign(rn_kit_ant=p.rn_kit.shift(1), ok_ant=p.ocup_mapa.shift(1))
    k2 = k2[k2.energia_kitinete_kwh.notna() & (k2.quartos_kit > 0) & k2.ocup_mapa
            & k2.ok_ant.fillna(False).astype(bool) & (k2.competencia >= "2010-05-01")]
    for xs, nome in ((["rn_kit_ant"], "kit: kWh ~ noites K m-1"),
                     (["rn_kit_ant", "verao"], "kit: kWh ~ noites K m-1 + verão")):
        r = ajusta(k2, "energia_kitinete_kwh", xs, nome)
        print({a: b for a, b in r.items() if not a.startswith("_")})

    # ---------------- 4. intensidade --------------------------------------------------
    print("\n== 4. intensidade mensal (2009-2016) ==")
    i = p[p.ano.between(2009, 2016)].copy()
    for s, r in (("kwh", "kwh_por_rn"), ("m3", "m3_por_paxnoite")):
        e = i[i[f"eleg_{s}"] & i[r].notna()]
        lg = np.log(e[r])
        z = (lg - lg.median()) / (1.4826 * (lg - lg.median()).abs().median())
        i.loc[e.index, f"z_{s}"] = z
        print(f"{r}: elegíveis {len(e)}, mediana {e[r].median():.2f}, p10 {e[r].quantile(.1):.2f},"
              f" p90 {e[r].quantile(.9):.2f}")
        print(" por fase da temporada:", e.groupby(e.mes.map(
            lambda m: "alta" if m in (12, 1, 2) else "media" if m in (3, 7, 11) else "baixa"))[r]
            .median().round(2).to_dict())
        out = e.loc[z.abs() > 2.5, ["competencia", r, "rn_pousada", "pax_noites",
                                    "energia_pousada_kwh", "agua_m3"]]
        print(" outliers |z robusto|>2,5:\n", out.round(2).to_string(index=False))
    print("\n meses não elegíveis (contagem por motivo):")
    for s, cl in (("kwh", "cl_energia_pousada_kwh"), ("m3", "cl_agua_m3")):
        ne = i[~i[f"eleg_{s}"]]
        print(f" {s}:", ne.assign(motivo=np.where(~ne.ocup_mapa.fillna(False).astype(bool),
                                                  "ocupacao_cadastro", ne[cl]))
              .motivo.value_counts().to_dict())
    print(" cobertura de pax: reserva-noites sem pax =",
          int(i.res_noite_sem_pax.sum()), "de", int(i.res_noite.sum()))

    # ---------------- 5. fixo x variável ------------------------------------------------
    print("\n== 5. regressões (só meses elegíveis) ==")
    eK = p[p.eleg_kwh & p.ano.between(2009, 2016)]
    eKl = p[p.eleg_kwh_lag & p.ano.between(2009, 2016)]
    eK2 = p[p.eleg_kwh_lag2 & p.ano.between(2009, 2016)]
    eW = p[p.eleg_m3 & p.ano.between(2009, 2016)]
    eWl = p[p.eleg_m3_lag & p.ano.between(2009, 2016)]
    specs = [
        ajusta(eK, "energia_pousada_kwh", ["rn_pousada"], "E1 kWh ~ RN do mês"),
        ajusta(eKl, "energia_pousada_kwh", ["rn_pousada_ant"], "E2 kWh ~ RN do mês anterior"),
        ajusta(eKl, "energia_pousada_kwh", ["rn_pousada_media2"], "E3 kWh ~ média RN (m, m-1)"),
        ajusta(eKl, "energia_pousada_kwh", ["rn_pousada", "rn_pousada_ant"], "E4 kWh ~ RN m + RN m-1"),
        ajusta(eKl, "energia_pousada_kwh", ["rn_pousada_media2", "quartos_pousada"],
               "E5 kWh ~ média RN + nº quartos"),
        ajusta(eK2, "energia_pousada_kwh", ["rn_pousada_ant", "rn_pousada_ant2"],
               "E6 kWh ~ RN m-1 + RN m-2"),
        ajusta(eKl, "energia_pousada_kwh", ["rn_pousada_ant", "verao"],
               "E7 kWh ~ RN m-1 + verão (conta jan-abr)"),
        ajusta(eKl, "energia_pousada_kwh", ["rn_pousada_ant", "verao", "quartos_pousada"],
               "E8 kWh ~ RN m-1 + verão + nº quartos"),
        ajusta(eW, "agua_m3", ["pax_noites"], "W1 m3 ~ pax-noites do mês"),
        ajusta(eWl, "agua_m3", ["pax_noites_ant"], "W4 m3 ~ pax-noites m-1"),
        ajusta(eWl, "agua_m3", ["pax_noites", "pax_noites_ant"], "W5 m3 ~ pax-noites m + m-1"),
        ajusta(eW, "agua_m3", ["rn"], "W2 m3 ~ RN do mês"),
        ajusta(eWl, "agua_m3", ["pax_noites_media2"], "W3 m3 ~ média pax-noites (m, m-1)"),
    ]
    reg = pd.DataFrame([{a: b for a, b in s.items() if not a.startswith("_")} for s in specs])
    print(reg.to_string(index=False))
    reg.to_csv(DOCS / "02_regressoes.csv", sep=";", index=False, encoding="utf-8-sig")

    for nome in ("E8 kWh ~ RN m-1 + verão + nº quartos", "W5 m3 ~ pax-noites m + m-1"):
        s = next(x for x in specs if x["especificacao"] == nome)
        d = s["_dados"].assign(prev=s["_modelo"].fittedvalues, res=s["_modelo"].resid)
        d["res_pct"] = 100 * d.res / d.prev
        y = s["y"]
        print(f"\n{nome}: maiores resíduos")
        print(d.reindex(d.res.abs().sort_values(ascending=False).index)
              [["competencia", y, "prev", "res", "res_pct"]].head(8).round(1).to_string(index=False))
        print(" resíduo médio por mês do ano:",
              d.groupby("mes").res.mean().round(0).astype(int).to_dict())
        print(" resíduo médio por ano:", d.groupby("ano").res.mean().round(0).astype(int).to_dict())

    # estabilidade: E3 por período de configuração de quartos
    print("\nE7 por período de quartos da casa principal (9 x 11):")
    for rotulo, g in eKl.groupby(np.where(eKl.competencia < "2015-01-01", "9 quartos", "11 quartos")):
        r = ajusta(g, "energia_pousada_kwh", ["rn_pousada_ant", "verao"], "")
        print(f"  {rotulo}: n={r['n']} intercepto={r['intercepto']} (ep {r['ep_intercepto']}) "
              f"kWh/RN={r['coef_rn_pousada_ant']} (ep {r['ep_rn_pousada_ant']}) "
              f"verão={r['coef_verao']} r2={r['r2']}")
    print("\nPiso empírico: contas cujos 2 meses anteriores tiveram ocupação muito baixa")
    piso = eK2[(eK2.rn_pousada_ant <= 40) & (eK2.rn_pousada_ant2 <= 40)]
    print(piso[["competencia", "rn_pousada_ant2", "rn_pousada_ant", "rn_pousada",
                "energia_pousada_kwh"]].to_string(index=False))
    pw = eWl[(eWl.pax_noites_ant <= 120) & (eWl.pax_noites <= 120)]
    print(pw[["competencia", "pax_noites_ant", "pax_noites", "agua_m3"]].to_string(index=False))
    print("\nE7 sem 2015-2016 (testa se o ajuste depende do ano atípico):")
    r = ajusta(eKl[eKl.ano <= 2014], "energia_pousada_kwh", ["rn_pousada_ant", "verao"], "")
    print({a: b for a, b in r.items() if not a.startswith("_")})

    # ---------------- 6. Simples e folha x receita ------------------------------------------
    print("\n== 6a. Simples / receita ==")
    a = p[p.ano.between(2009, 2016)].copy()
    a["simples_real"] = a.simples_rs.where(a.cl_simples_rs.eq("real"))
    a["receita_ant"] = a.receita.shift(1)
    sr = a[a.simples_real.notna()]
    g = sr.groupby("ano").agg(meses=("mes", "size"), simples=("simples_real", "sum"),
                              receita_mesmo_mes=("receita", "sum"),
                              receita_mes_anterior=("receita_ant", "sum"))
    g["aliq_mesmo_mes_pct"] = 100 * g.simples / g.receita_mesmo_mes
    g["aliq_mes_ant_pct"] = 100 * g.simples / g.receita_mes_anterior
    print(g.round(2).to_string())
    tot = 100 * sr.simples_real.sum() / sr.receita_ant.sum()
    print(f"alíquota efetiva no período (meses reais, receita do mês anterior): {tot:.2f}%")
    print("exemplos:")
    print(sr[sr.competencia.isin(pd.to_datetime(["2012-01-01", "2012-02-01", "2014-10-01",
                                                  "2015-09-01", "2016-02-01"]))]
          [["competencia", "simples_real", "receita", "receita_ant"]].round(2).to_string(index=False))

    print("\n== 6b. folha / receita ==")
    a["sal_real"] = a.salarios_rs.where(a.cl_salarios_rs.eq("real"))
    fr = a[a.sal_real.notna()]
    h = fr.groupby("ano").agg(meses=("mes", "size"), folha=("sal_real", "sum"),
                              receita=("receita", "sum"))
    h["folha_media_mes"] = h.folha / h.meses
    h["folha_pct_receita"] = 100 * h.folha / h.receita
    print(h.round(1).to_string())


if __name__ == "__main__":
    main()
