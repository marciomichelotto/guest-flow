# Guest Flow — instruções para o Claude Code

## Projeto
Data warehouse de uma pousada do litoral do Paraná (modelagem Kimball), com dados reais de 2006 a 2017.
- dbt + DuckDB local (desenvolvimento) → Snowflake (consumo): scripts/carrega_snowflake.py copia o raw e o dbt roda com --target snowflake.
- Power BI conecta no Snowflake.
- financeiro/: projeto dbt próprio (custos, margem de contribuição, ponto de equilíbrio). Lê o banco do v2 só para leitura. Ainda em construção.
- Briefing de ingestão (fontes, codificação do mapa, janela válida, decisões de modelagem): docs/briefing_ingestao.md.

## Repositórios
- Público (vitrine): marciomichelotto/guest-flow
- Privado (dados reais e relatórios com números): marciomichelotto/guest-flow-dados, em C:\dev\guest-flow-dados

## Privacidade (regras inegociáveis)
- Nunca commitar no público: financeiro/fonte/, financeiro/data/, *.duckdb, *.xlsx, financeiro/docs/*.csv, *.html e *.md (exceto 01_anexo_colunas.md), e a pasta data/ da raiz.
- financeiro/dbt/seeds/parametros_custo.csv: no público é fictício; no PC é o real, com skip-worktree. Nunca desfazer o skip-worktree nem commitar esse arquivo sem me perguntar.
- Nenhum valor real em R$, salário, imposto ou dado de pessoa em código, comentário, commit, issue ou PR do público. Relatório com número real vai para o privado.
- Antes de todo commit: mostrar git diff --cached --name-only e procurar valores reais nos arquivos.

## Como rodar
- Usar o Python do Anaconda e rodar o dbt como: python -m dbt.cli.main (o comando dbt solto é outra instalação, sem o adaptador duckdb).
- Financeiro: em financeiro\dbt, python -m dbt.cli.main build --profiles-dir . (esperado: 57 pass, 3 avisos intencionais: assert_flag_suspeito, assert_dias_ciclo_plausivel, assert_simples_registrado_vs_tabela).

## Fluxo de trabalho
- Uma issue por tarefa. Uma branch por issue (ex.: 12-ponto-equilibrio). Commit com "Closes #12". Push da branch e Pull Request para a main; eu faço o merge.
- Perguntar antes de: push, apagar arquivo, mudar estrutura de pastas, force-push.
- Não mexer sem pedido em powerbi/guest_flow.Report/definition/pages/pages.json, briefing_snowflake_ai.md e guest_flow_treino_sql_v2.sql.
