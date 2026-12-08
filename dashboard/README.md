# Dashboard (Power BI)

O dashboard é gerado como código: `scripts/gerar_pbip.py` escreve um projeto do Power BI (`.pbip`), com o modelo semântico em TMDL e o relatório em PBIR, a partir dos dados exportados pelo pipeline. Assim, modelo, medidas e visuais ficam versionados e revisáveis como texto, e qualquer pessoa recria o dashboard idêntico.

![Visão geral](img/01_visao_geral.png)
![Atraso x satisfação](img/02_atraso_satisfacao.png)
![Etapas, frete e vendedores](img/03_etapas_vendedores.png)

## Como abrir

```bash
python scripts/etl.py
python scripts/exportar_powerbi.py   # CSVs do modelo em data/processed/powerbi/
python scripts/gerar_pbip.py         # projeto em dashboard/pbip/
```

Depois, abra `dashboard/pbip/AnaliseLogistica.pbip` no Power BI Desktop. A pasta `dashboard/pbip/` não é versionada, porque o projeto aponta para os CSVs da sua máquina (parâmetro `PastaDados`).

## Modelo (esquema estrela)

```
dim_estado[uf] 1 ──── * fato_pedidos[uf_cliente]
dim_estado[uf] 1 ──── * fato_pedido_vendedor[uf_cliente]
dCalendario[Data] 1 ── * fato_pedidos[data_compra]
dCalendario[Data] 1 ── * fato_pedido_vendedor[data_compra]
dim_vendedor[seller_id] 1 ── * fato_pedido_vendedor[seller_id]
```

| Tabela | Grão | Papel |
|---|---|---|
| `fato_pedidos` | 1 pedido | atraso, prazos, frete, nota |
| `fato_pedido_vendedor` | 1 par (pedido, vendedor) | análise por vendedor |
| `dim_estado` | 1 UF | estado e região |
| `dim_vendedor` | 1 vendedor | id abreviado, cidade e UF |
| `dCalendario` | 1 dia | tabela de datas (DAX) |

Todas as relações são 1:N com filtro da dimensão para o fato. As duas tabelas fato não se relacionam entre si; os filtros de período e de estado chegam a ambas pelas dimensões.

## Medidas DAX principais

```dax
Pedidos Entregues = CALCULATE(COUNTROWS(fato_pedidos), KEEPFILTERS(fato_pedidos[entregue] = 1))
Pedidos Atrasados = CALCULATE(COUNTROWS(fato_pedidos), KEEPFILTERS(fato_pedidos[atrasado] = 1))
Taxa de Atraso    = DIVIDE([Pedidos Atrasados], [Pedidos Entregues])
Frete % do Valor  = CALCULATE(DIVIDE(SUM(fato_pedidos[valor_frete]), SUM(fato_pedidos[valor_produtos])),
                              KEEPFILTERS(fato_pedidos[entregue] = 1))
Pedidos Avaliados = CALCULATE(COUNTROWS(fato_pedidos), KEEPFILTERS(fato_pedidos[entregue] = 1),
                              KEEPFILTERS(NOT ISBLANK(fato_pedidos[review_score])))
% Notas 1-2       = DIVIDE(CALCULATE([Pedidos Avaliados], KEEPFILTERS(fato_pedidos[review_score] <= 2)),
                           [Pedidos Avaliados])
```

**Por que `KEEPFILTERS`:** sem ele, o filtro dentro do `CALCULATE` *substitui* o filtro que o visual aplica na mesma coluna. Num gráfico com a nota na legenda, por exemplo, cada fatia mostraria o total de pedidos avaliados, e não os pedidos daquela nota. Com `KEEPFILTERS`, os dois filtros se combinam.

A lista completa (15 medidas no fato de pedidos e 6 no fato por vendedor) está em `scripts/gerar_pbip.py`. O ranking de vendedores usa medidas com volume mínimo (`IF([Vendedor Pedidos] >= 50, …)`), o mesmo critério do `HAVING` em `sql/05_vendedores_atraso.sql`.

## Páginas

| Página | Conteúdo |
|---|---|
| Visão geral | 6 indicadores, taxa de atraso por mês e por estado |
| Atraso x satisfação | nota no prazo x atrasado, nota e distribuição das notas por faixa de atraso |
| Etapas, frete e vendedores | dias de postagem e de transporte, frete por região, ranking de vendedores (50+ pedidos) |

Todas as páginas têm filtros de período da compra, região e UF.

## Números de controle

Sem filtros, o dashboard bate com as consultas SQL:

| Medida | Valor | Fonte |
|---|---|---|
| Pedidos Entregues | 96.203 | `sql/01_taxa_atraso.sql` |
| Taxa de Atraso | 6,8% | `sql/01_taxa_atraso.sql` |
| Prazo Médio | 12,5 dias | `sql/02_tempo_etapas.sql` |
| Nota Média No Prazo / Atrasado | 4,29 / 2,27 | `sql/04_atraso_vs_nota.sql` |
| Frete % do Valor: Norte / Sudeste | 22,7% / 15,2% | `sql/03_frete.sql` |
