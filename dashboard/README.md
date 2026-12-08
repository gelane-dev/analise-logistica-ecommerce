# Dashboard (Power BI)

Arquivo: `analise_logistica.pbix` · Prints: [`img/`](img/)

## 1. Gerar os dados do modelo

```bash
python scripts/etl.py
python scripts/exportar_powerbi.py
```

Os CSVs saem em `data/processed/powerbi/`, com separador `;` e vírgula decimal (padrão pt-BR).

| Tabela | Grão | Papel |
|---|---|---|
| `fato_pedidos` | 1 pedido | fato principal (atraso, prazos, frete, nota) |
| `fato_pedido_vendedor` | 1 par (pedido, vendedor) | fato da análise por vendedor |
| `dim_estado` | 1 UF | UF, nome do estado e região |
| `dim_vendedor` | 1 vendedor | id abreviado, cidade e UF |
| `dCalendario` | 1 dia | criada em DAX (abaixo) |

## 2. Modelo (esquema estrela)

```
dim_estado[uf] 1 ──── * fato_pedidos[uf_cliente]
dim_estado[uf] 1 ──── * fato_pedido_vendedor[uf_cliente]
dCalendario[Data] 1 ── * fato_pedidos[data_compra]
dCalendario[Data] 1 ── * fato_pedido_vendedor[data_compra]
dim_vendedor[seller_id] 1 ── * fato_pedido_vendedor[seller_id]
```
Todas as relações são 1:N com filtro em **direção única** (da dimensão para o fato).
As duas tabelas fato **não** se relacionam entre si; os filtros de estado e de período chegam a ambas pelas dimensões.

### Tabela calendário (Modelagem → Nova tabela)
```dax
dCalendario =
ADDCOLUMNS (
    CALENDAR ( DATE ( 2017, 1, 1 ), DATE ( 2018, 8, 31 ) ),
    "Ano", YEAR ( [Date] ),
    "Mês Nº", MONTH ( [Date] ),
    "Mês", FORMAT ( [Date], "mmm/yy" ),
    "Ano-Mês", FORMAT ( [Date], "yyyy-mm" )
)
```
Renomeie a coluna `Date` para `Data`, classifique `Mês` por `Ano-Mês` e marque a tabela como **tabela de datas**.

## 3. Medidas DAX

Crie uma tabela vazia `_Medidas` (Inserir dados → OK) para guardar as medidas.

```dax
Pedidos Entregues =
CALCULATE ( COUNTROWS ( fato_pedidos ), fato_pedidos[entregue] = 1 )

Pedidos Atrasados =
CALCULATE ( COUNTROWS ( fato_pedidos ), fato_pedidos[atrasado] = 1 )

Taxa de Atraso =
DIVIDE ( [Pedidos Atrasados], [Pedidos Entregues] )

Prazo Médio (dias) =
CALCULATE ( AVERAGE ( fato_pedidos[dias_total] ), fato_pedidos[entregue] = 1 )

Prazo Prometido Médio (dias) =
CALCULATE ( AVERAGE ( fato_pedidos[prazo_prometido_dias] ), fato_pedidos[entregue] = 1 )

Frete Médio por Pedido =
CALCULATE ( AVERAGE ( fato_pedidos[valor_frete] ), fato_pedidos[entregue] = 1 )

Frete % do Valor =
CALCULATE (
    DIVIDE ( SUM ( fato_pedidos[valor_frete] ), SUM ( fato_pedidos[valor_produtos] ) ),
    fato_pedidos[entregue] = 1
)

Nota Média =
CALCULATE ( AVERAGE ( fato_pedidos[review_score] ), fato_pedidos[entregue] = 1 )

Nota Média No Prazo =
CALCULATE ( [Nota Média], fato_pedidos[atrasado] = 0 )

Nota Média Atrasado =
CALCULATE ( [Nota Média], fato_pedidos[atrasado] = 1 )

% Notas 1-2 =
DIVIDE (
    CALCULATE ( COUNTROWS ( fato_pedidos ), fato_pedidos[entregue] = 1, fato_pedidos[review_score] <= 2 ),
    CALCULATE ( COUNTROWS ( fato_pedidos ), fato_pedidos[entregue] = 1, NOT ISBLANK ( fato_pedidos[review_score] ) )
)

Dias Postagem (média) =
CALCULATE ( AVERAGE ( fato_pedidos[dias_postagem] ), fato_pedidos[entregue] = 1 )

Dias Transporte (média) =
CALCULATE ( AVERAGE ( fato_pedidos[dias_transporte] ), fato_pedidos[entregue] = 1 )

% Postagem Fora do Prazo =
CALCULATE ( AVERAGE ( fato_pedidos[postagem_fora_prazo] ), fato_pedidos[entregue] = 1 )

-- Medidas da tabela por vendedor
Vend · Pedidos =
CALCULATE ( COUNTROWS ( fato_pedido_vendedor ), fato_pedido_vendedor[entregue] = 1 )

Vend · Taxa de Atraso =
DIVIDE (
    CALCULATE ( COUNTROWS ( fato_pedido_vendedor ), fato_pedido_vendedor[atrasado] = 1 ),
    [Vend · Pedidos]
)

Vend · % Postagem Fora do Prazo =
CALCULATE ( AVERAGE ( fato_pedido_vendedor[postagem_fora_prazo] ), fato_pedido_vendedor[entregue] = 1 )
```
Formato: as taxas e os percentuais como **Porcentagem, 1 casa**; dias e notas com **1 ou 2 casas**; frete como **Moeda R$**.

## 4. Páginas e visuais

Aplique o tema: **Exibição → Temas → Procurar temas → `dashboard/tema_olist.json`**.

**Filtros (em todas as páginas):** segmentação de `dCalendario[Data]` (entre datas), `dim_estado[regiao]` e `dim_estado[uf]` (lista suspensa). Sincronize os filtros entre as páginas em *Exibição → Sincronizar segmentações*.

### Página 1: Visão geral
| Visual | Configuração |
|---|---|
| 6 cartões | Pedidos Entregues · Taxa de Atraso · Prazo Médio · Frete Médio por Pedido · Frete % do Valor · Nota Média |
| Gráfico de linhas | Eixo: `dCalendario[Mês]` · Valor: Taxa de Atraso |
| Barras horizontais | Eixo: `dim_estado[uf]` · Valor: Taxa de Atraso · ordenar do maior para o menor |
| Mapa coroplético (opcional) | Local: `dim_estado[estado]` · Saturação: Taxa de Atraso |

### Página 2: Atraso x satisfação
| Visual | Configuração |
|---|---|
| 2 cartões | Nota Média No Prazo · Nota Média Atrasado |
| Colunas | Eixo: `fato_pedidos[faixa_atraso]` · Valor: Nota Média |
| Colunas 100% empilhadas | Eixo: `fato_pedidos[faixa_atraso]` · Legenda: `review_score` · Valor: contagem de `order_id` |

### Página 3: Etapas, frete e vendedores
| Visual | Configuração |
|---|---|
| Barras agrupadas | Eixo: `fato_pedidos[atrasado]` · Valores: Dias Postagem (média), Dias Transporte (média) |
| Barras | Eixo: `dim_estado[regiao]` · Valor: Frete % do Valor |
| Tabela | `dim_vendedor[vendedor]`, `dim_vendedor[uf]`, Vend · Pedidos, Vend · Taxa de Atraso, Vend · % Postagem Fora do Prazo. Filtro do visual: Vend · Pedidos ≥ 50. Formatação condicional (barras) em Vend · Taxa de Atraso |

## 5. Números de controle

Sem nenhum filtro, o dashboard precisa mostrar os mesmos valores das consultas SQL:

| Medida | Valor esperado | Fonte |
|---|---|---|
| Pedidos Entregues | 96.203 | `sql/01_taxa_atraso.sql` |
| Taxa de Atraso | 6,8% | `sql/01_taxa_atraso.sql` |
| Prazo Médio | 12,5 dias | `sql/02_tempo_etapas.sql` |
| Nota Média No Prazo / Atrasado | 4,29 / 2,27 | `sql/04_atraso_vs_nota.sql` |

Se algum número não bater, verifique as relações e o filtro `entregue = 1` nas medidas.

## 6. Prints
Exporte cada página em `dashboard/img/` com os nomes `01_visao_geral.png`, `02_atraso_satisfacao.png` e `03_etapas_vendedores.png`.
