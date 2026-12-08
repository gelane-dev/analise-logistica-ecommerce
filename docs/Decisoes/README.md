# Decisões

Registro curto: **contexto → decisão → por quê → alternativa descartada**.

## D001: SQLite como banco analítico
- **Decisão:** carregar os dados limpos em SQLite (`data/processed/olist.db`).
- **Por quê:** é um único arquivo, não exige servidor e qualquer pessoa reproduz o projeto. O volume (~100 mil pedidos, ~1 milhão de linhas no total) cabe com folga.
- **Descartada:** PostgreSQL. Funciona, mas obrigaria quem clona o repositório a instalar e configurar um servidor.
- **Atenção:** SQLite não tem tipo DATE nativo. As datas ficam como texto ISO (`YYYY-MM-DD HH:MM:SS`) e são calculadas com `julianday()` e `strftime()`.

## D002: dados fora do Git
- **Decisão:** CSVs e banco ficam no `.gitignore`. O `data/README.md` ensina a baixar os dados.
- **Por quê:** os arquivos somam ~120 MB, a licença pede atribuição e o processo precisa ser reproduzível a partir da fonte original.

## D003: definição de atraso — ⏳ pendente (Etapa 2)
Ver [[Metricas]].

## D004: como o Power BI lê os dados — ⏳ pendente (Etapa 6)
- **Opção A:** ODBC do SQLite (exige instalar o driver no Windows)
- **Opção B:** o ETL exporta tabelas analíticas em CSV para `data/processed/` e o Power BI importa
- Decidir na Etapa 6, considerando a facilidade de reprodução.
