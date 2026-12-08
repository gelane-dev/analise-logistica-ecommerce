# Análise de Desempenho Logístico de E-commerce

Análise de ponta a ponta (**Python/pandas → SQLite → SQL → Power BI**) do desempenho logístico de um marketplace brasileiro, com **96.203 pedidos entregues** entre jan/2017 e ago/2018 ([dataset público da Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)).

## Contexto

Em e-commerce, a entrega faz parte do produto. Um atraso gera contato no SAC, avaliação negativa e cliente que não volta a comprar. Trabalhei 4 anos em logística (estoque, conferência e expedição) e vi de perto como um gargalo em uma etapa da operação se espalha pelas seguintes. Neste projeto, uso dados reais para medir **onde** o processo atrasa, **quanto** isso custa em satisfação do cliente e **quem** concentra os problemas.

## Principais resultados

| Indicador | Valor |
|---|---|
| Pedidos entregues analisados | **96.203** |
| Taxa de entregas atrasadas | **6,8%** |
| Prazo médio de entrega (compra → cliente) | **12,5 dias** (mediana 10,2) |
| Prazo médio prometido ao cliente | **24,3 dias** |
| Nota média: no prazo x atrasado | **4,29 x 2,27** |
| Frete como % do valor dos produtos: Norte x Sudeste | **22,7% x 15,2%** |

### 1. O atraso se concentra no Nordeste e em picos de demanda
A taxa geral é de 6,8%, mas chega a **12,8% no Nordeste**, o dobro do Sul (5,9%) e do Sudeste (6,1%). Alagoas (21,5%) e Maranhão (17,5%) lideram. O Rio de Janeiro destoa do Sudeste, com 12,1% de atraso sobre um volume alto (12,3 mil pedidos). Ao longo do tempo, a taxa sobe para **12,4% em nov/2017** (Black Friday) e para **14,1% e 19,0% em fev–mar/2018**.

![Taxa de atraso por mês](reports/figuras/01_atraso_por_mes.png)
![Taxa de atraso por estado](reports/figuras/02_atraso_por_estado.png)

### 2. O gargalo é o transporte, mas o vendedor que posta fora do prazo multiplica o risco
O transporte ocupa a maior parte do ciclo: mediana de **7,1 dias**, contra 1,8 dia de postagem e menos de 1 dia de aprovação. Nos pedidos atrasados, o transporte salta de 8,0 para **27,9 dias**, o que corresponde a **~87% dos dias a mais**.
A postagem também pesa. Os **8,9% dos pedidos** em que o vendedor postou depois do prazo-limite têm **21,1% de atraso**, contra 5,4% quando ele posta no prazo (**3,9 vezes mais**).

![Tempo por etapa](reports/figuras/03_tempo_por_etapa.png)

### 3. O frete pesa mais no Norte/Nordeste e em produtos baratos ou pesados
O frete equivale a **22,7% do valor dos produtos no Norte** e **21,7% no Nordeste**, contra 15,2% no Sudeste (cerca de 50% a mais). A rota explica parte disso: os pedidos **interestaduais** (64% do total) pagam R$ 26,94 de frete médio, contra R$ 15,35 dentro do mesmo estado, e **atrasam quase o dobro** (8,1% x 4,5%). Por categoria, o frete pesa mais em **eletrônicos** (29,5%, itens baratos) e **móveis de escritório** (25,0%, peso médio de 11 kg).

![Frete por região](reports/figuras/05_frete_por_regiao.png)

### 4. O atraso derruba a nota em 2 pontos
A nota média cai de **4,29 para 2,27** quando o pedido atrasa (IC 95% da diferença: 1,98 a 2,06). As notas 1–2 passam de **9,2% para 62,4%**. O efeito cresce com o atraso: com 8 ou mais dias de atraso, a nota fica em torno de 1,7. A queda se repete em **todas as regiões** (de 1,9 a 2,1 pontos) e o tamanho do efeito é grande (correlação rank-biserial de 0,64, teste de Mann-Whitney).

![Nota por faixa de atraso](reports/figuras/04_nota_por_faixa_de_atraso.png)

### 5. Os atrasos acompanham o volume dos vendedores; a alavanca é o prazo de postagem
**98 vendedores (3,3%) somam metade dos atrasos**, mas eles também atendem **41,6% dos pedidos**. A concentração vem principalmente do volume, não de um pequeno grupo de vendedores ruins. Mais da metade dos vendedores (56,8%) não teve nenhum atraso. Entre os que têm 50 pedidos ou mais, os piores chegam a 20–30% de atraso e costumam postar fora do prazo-limite com frequência.

### 6. A promessa de prazo é muito folgada (bônus)
O prazo prometido médio é de **24,3 dias**, mas a entrega real leva **12,5**. **74% dos pedidos chegam 8 ou mais dias antes** do prometido. Os estados do Norte com promessas de cerca de 40 dias ou mais (AM, AP, RO, AC) têm as **menores** taxas de atraso (2,8% a 3,8%). Ou seja, a taxa de atraso mede tanto a operação quanto a calibragem da promessa.

![Prazo prometido x real](reports/figuras/06_prazo_prometido.png)

### Recomendações
1. **Monitorar o prazo de postagem do vendedor** e alertar antes do vencimento. É o fator com maior efeito sobre o atraso (3,9 vezes mais) e o mais controlável.
2. **Revisar as rotas e as transportadoras do Nordeste e do Rio de Janeiro**, onde o transporte concentra os atrasos.
3. **Calibrar a promessa de prazo por rota**: encurtar onde há folga (pode aumentar a conversão no checkout) e ampliar a margem nas rotas críticas e nos picos de demanda.
4. **Reforçar a capacidade em datas sazonais**, como a Black Friday.

## Perguntas de negócio → onde estão as respostas

| # | Pergunta | Consulta |
|---|---|---|
| 1 | Taxa de atraso por estado e mês | [`sql/01_taxa_atraso.sql`](sql/01_taxa_atraso.sql) |
| 2 | Tempo de cada etapa e gargalo | [`sql/02_tempo_etapas.sql`](sql/02_tempo_etapas.sql) |
| 3 | Peso do frete por região e categoria | [`sql/03_frete.sql`](sql/03_frete.sql) |
| 4 | Impacto do atraso na nota | [`sql/04_atraso_vs_nota.sql`](sql/04_atraso_vs_nota.sql) + [notebook](notebooks/02_atraso_vs_nota.ipynb) |
| 5 | Vendedores que concentram atrasos | [`sql/05_vendedores_atraso.sql`](sql/05_vendedores_atraso.sql) |
| 6 | Realismo do prazo prometido | [`sql/06_prazo_prometido.sql`](sql/06_prazo_prometido.sql) |

As consultas usam `JOIN`, `GROUP BY`/`HAVING`, CTEs, `CASE`, funções de janela (`RANK`, `ROW_NUMBER`, `SUM() OVER` acumulado, mediana e percentil 90 calculados à mão) e janela nomeada (`WINDOW`). Os resultados ficam em [`reports/tabelas/`](reports/tabelas/).

## Dashboard (Power BI)

São três páginas, com filtros de período, região e estado. O dashboard é **gerado como código** (`scripts/gerar_pbip.py`): o modelo em estrela, as medidas DAX e os visuais ficam versionados como texto, no formato de projeto do Power BI (TMDL + PBIR). Os detalhes estão em [`dashboard/README.md`](dashboard/README.md).

![Visão geral](dashboard/img/01_visao_geral.png)
![Atraso x satisfação](dashboard/img/02_atraso_satisfacao.png)
![Etapas, frete e vendedores](dashboard/img/03_etapas_vendedores.png)

## Tratamento dos dados

O diagnóstico completo está em [`notebooks/01_exploracao.ipynb`](notebooks/01_exploracao.ipynb).

| Problema encontrado | Decisão |
|---|---|
| A data prometida não tem horário (sempre 00:00) | Atraso = **data** da entrega > **data** prometida. Comparar data e hora inflaria a taxa de 6,8% para 8,1% |
| 1.350 pedidos postados antes da aprovação registrada (~17 h de diferença) | O pedido continua na análise; a duração da etapa inconsistente vira `NULL` |
| 551 pedidos com mais de uma avaliação | Fica a mais recente |
| Frete e preço vêm por item | Agregados por pedido **antes** do JOIN, para não duplicar valores |
| Meses das pontas com poucos pedidos (2016 e set–out/2018) | Período de jan/2017 a ago/2018 |
| ~1 milhão de linhas de geolocalização com repetição | 1 linha por prefixo de CEP |
| 610 produtos sem categoria e 2 categorias sem tradução | `sem_categoria` e tradução manual |

O ETL também checa a integridade referencial (itens sem pedido, pedidos sem cliente etc.) e interrompe a carga se algo falhar.

## Limitações

- **Período e escopo:** dados de 2016–2018, de um único marketplace e anonimizados. Os padrões podem ter mudado.
- **Sem identificação da transportadora:** dá para dizer que o transporte é o gargalo, mas não qual transportadora.
- **Estudo observacional:** o atraso está fortemente associado à nota baixa, e o efeito se mantém dentro de cada região. Mesmo assim, outros problemas do pedido (produto errado, avaria) podem acompanhar o atraso.
- **Pedidos sem entrega:** pedidos ainda em trânsito (`shipped`) ou cancelados ficam fora da taxa de atraso. Se parte deles atrasou, a taxa dos últimos meses pode estar subestimada.
- **Pedidos com mais de um vendedor** (1,3%): o atraso do pedido é atribuído a todos os vendedores envolvidos.

## Stack e estrutura

**Python** (pandas, scipy, matplotlib) · **SQLite** · **SQL** · **Power BI** · **Jupyter**

```
├── data/              # instruções de download (os dados não são versionados)
├── notebooks/         # 01 exploração e qualidade · 02 teste estatístico atraso x nota
├── scripts/
│   ├── etl.py               # CSV → limpeza → SQLite (com validação de integridade)
│   ├── rodar_consultas.py   # executa sql/0*.sql → reports/tabelas/
│   ├── gerar_graficos.py    # reports/tabelas/ → reports/figuras/
│   ├── exportar_powerbi.py  # views → CSVs do modelo do dashboard
│   └── gerar_pbip.py        # dashboard como código: projeto Power BI (TMDL + PBIR)
├── sql/
│   ├── schema.sql           # DDL: tabelas, chaves e índices
│   ├── views/               # vw_fato_pedidos e vw_fato_pedido_vendedor (regras de negócio)
│   └── 01…06_*.sql          # uma consulta comentada por pergunta
├── reports/           # tabelas (CSV) e figuras (PNG) geradas
├── dashboard/         # Power BI: documentação do modelo, tema e prints
└── docs/              # documentação do projeto: métricas, decisões e dicionário de dados
```

## Como rodar

```bash
git clone https://github.com/gelane-dev/analise-logistica-ecommerce.git
cd analise-logistica-ecommerce

python -m venv .venv
.venv\Scripts\activate          # Windows  (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt

# 1. Dados: siga data/README.md (os CSVs vão para data/raw/)
# 2. Pipeline
python scripts/etl.py               # gera data/processed/olist.db (~20 s)
python scripts/rodar_consultas.py   # executa as consultas e salva os resultados
python scripts/gerar_graficos.py    # gera os gráficos
python scripts/exportar_powerbi.py  # gera os dados do dashboard
python scripts/gerar_pbip.py        # gera o dashboard: abra dashboard/pbip/AnaliseLogistica.pbip no Power BI Desktop
```

## Fonte dos dados

Olist, *Brazilian E-Commerce Public Dataset*, disponível no Kaggle sob a licença CC BY-NC-SA 4.0. Os dados são públicos e anonimizados.
