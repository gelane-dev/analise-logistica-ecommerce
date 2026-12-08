# Decisões

Registro curto: **contexto → decisão → por quê → alternativa descartada**.

## D001: SQLite como banco analítico
- **Decisão:** carregar os dados limpos em SQLite (`data/processed/olist.db`).
- **Por quê:** é um único arquivo, não exige servidor e qualquer pessoa reproduz o projeto. O volume (~100 mil pedidos, ~570 mil linhas depois da limpeza) cabe com folga.
- **Descartada:** PostgreSQL. Funciona, mas obrigaria quem clona o repositório a instalar e configurar um servidor.
- **Atenção:** SQLite não tem tipo DATE. As datas ficam como texto ISO e os cálculos usam `julianday()`/`date()`. Também não há `MEDIAN()`; a mediana é calculada com `ROW_NUMBER()`.

## D002: dados fora do Git
- **Decisão:** CSVs e banco ficam no `.gitignore`. O `data/README.md` ensina a baixar os dados.
- **Por quê:** os arquivos somam ~120 MB e o processo precisa ser reproduzível a partir da fonte original.

## D003: atraso comparado por data, não por data e hora
- **Contexto:** `order_estimated_delivery_date` está sempre às 00:00.
- **Decisão:** `date(entrega) > date(prometida)`.
- **Por quê:** comparar data e hora marca como atrasado o pedido entregue no próprio dia prometido. A taxa subiria de 6,8% para 8,1% artificialmente.

## D004: Power BI lê CSVs exportados das views
- **Decisão:** `scripts/exportar_powerbi.py` gera CSVs (separador `;`, vírgula decimal) a partir das views.
- **Por quê:** não exige instalar o driver ODBC do SQLite no Windows, e as regras de negócio ficam no SQL (fonte única). O dashboard só soma e divide.
- **Descartada:** ODBC (instalação extra) e recalcular as regras em DAX (duplicaria a lógica e poderia gerar números diferentes).

## D005: período de análise
- **Decisão:** compras de jan/2017 a ago/2018.
- **Por quê:** 2016 tem 329 pedidos e um mês vazio; set–out/2018 têm 20 pedidos, 19 deles cancelados. As taxas mensais nesses meses não seriam confiáveis.

## D006: uma avaliação por pedido
- **Decisão:** em 551 pedidos com mais de uma avaliação, fica a mais recente (`review_answer_timestamp`).
- **Por quê:** evita contar o mesmo pedido duas vezes na nota média. A última avaliação representa a opinião final do cliente.

## D007: inconsistências de data mantidas no banco
- **Decisão:** os dados brutos de data não são alterados. A view transforma em `NULL` a **duração** de etapas negativas (1.350 postagens "antes" da aprovação).
- **Por quê:** o pedido continua válido para atraso e nota. Só aquela etapa não é confiável. Excluir o pedido inteiro descartaria informação boa.

## D008: atraso por vendedor no grão (pedido, vendedor)
- **Decisão:** em pedidos com mais de um vendedor (1,3%), o atraso do pedido conta para todos os vendedores. A postagem fora do prazo usa o prazo-limite de cada vendedor.
- **Alternativa:** usar só pedidos de um vendedor. Descartada porque o efeito é pequeno e ela tiraria volume de vendedores grandes.
