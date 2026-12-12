# Camada financeira do Guest Flow

Custos, margem de contribuição e ponto de equilíbrio de uma pousada, conectados à hospedagem do `guest-flow-v2`. Construída com dbt e DuckDB.

> **Os parâmetros deste repositório são fictícios.** O arquivo `dbt/seeds/parametros_custo.csv` traz valores ilustrativos, só para o projeto compilar e os testes rodarem. Os dados reais do negócio (planilhas, extratos, relatórios e parâmetros) não são versionados aqui.

## O que a camada faz

- Consolida despesas reais (energia, água, folha, impostos) e separa o que é medido do que é estimado. Toda linha carrega `origem_dado` (`real`, `derivado` ou `estimado`).
- Estima custos que a planilha não registra a partir de parâmetros em três cenários (`baixo`, `base`, `alto`), corrigidos pelo IPCA.
- Calcula a margem de contribuição mensal, o custo por origem e o ponto de equilíbrio.
- Testa a consistência: reconciliação com a fonte, vigências sem sobreposição, cenários em ordem, entre outros.

## Como rodar

Requer Python com `dbt-duckdb`. Os dados de entrada (`fonte/` e `data/raw/`) não vêm no repositório; para reproduzir, forneça uma planilha de despesas no formato esperado pelos scripts.

```powershell
cd financeiro\scripts
python extrai_contas.py        # planilha de despesas (em fonte\) -> data\raw
python extrai_pagamento.py     # forma de pagamento do cadastro -> data\raw
python carrega_indices.py      # IPCA (API do IBGE) e salário mínimo -> data\raw
cd ..\dbt
python -m dbt.cli.main build --profiles-dir .   # seeds, modelos e testes
```

O banco do `guest-flow-v2` é anexado **somente leitura**; nada nele é alterado.

## Parâmetros

`dbt/seeds/parametros_custo.csv` (separador `;`) define os direcionadores e valores de cada custo estimado. Linhas com `fonte` = `PENDENTE` estão sem valor e esperam preenchimento:

- informe `valor` nos três cenários (`baixo` ≤ `base` ≤ `alto`);
- informe em `preco_de` o mês a que o valor se refere; o modelo corrige pelo IPCA;
- se o valor mudou com o tempo, duplique as linhas com outro `vigente_de` e feche a anterior em `vigente_ate`.

## Estrutura

| Pasta | Conteúdo |
|---|---|
| `scripts/` | extração (`extrai_*`, `carrega_indices`) e análises exploratórias |
| `dbt/seeds/` | plano de contas, centros de custo, fornecedores, faixas do Simples, parâmetros, exceções de reconciliação |
| `dbt/models/` | `staging` → `intermediate` → `core` (dimensões e fatos) → `marts` |
| `dbt/tests/` | testes de consistência dos dados |
| `docs/` | anexo com o dicionário de colunas da base de origem |
