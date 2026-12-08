# Dicionário de Dados

## Modelo (como as tabelas se ligam)

```
customers ──1:N── orders ──1:N── order_items ──N:1── products ──N:1── category_translation
  (customer_id)     │  (order_id)        │
                    │                    └──N:1── sellers (seller_id)
                    ├──1:N── order_reviews (order_id)
                    └──1:N── order_payments (order_id)

geolocation: liga-se por prefixo de CEP (zip_code_prefix) a customers e sellers
```

**Grão** de cada tabela (o que uma linha representa). Isso é essencial para não somar valores em duplicidade:
- `orders`: 1 linha = 1 pedido
- `order_items`: 1 linha = 1 item de um pedido (um pedido pode ter vários itens e vários vendedores)
- `order_reviews`: 1 linha = 1 avaliação
- `order_payments`: 1 linha = 1 forma de pagamento usada no pedido

## Colunas que mais importam para as perguntas

### orders
| Coluna | Significado | Etapa do ciclo |
|---|---|---|
| `order_purchase_timestamp` | Data e hora da compra | início |
| `order_approved_at` | Pagamento aprovado | aprovação |
| `order_delivered_carrier_date` | Vendedor entregou à transportadora | postagem |
| `order_delivered_customer_date` | Cliente recebeu | entrega |
| `order_estimated_delivery_date` | Data **prometida** ao cliente | promessa |
| `order_status` | delivered, shipped, canceled, unavailable etc. | — |

### order_items
- `price`, `freight_value`: preço e frete **por item**. O frete de um pedido é a soma dos itens.
- `shipping_limit_date`: prazo-limite para o vendedor postar (o SLA de expedição do vendedor).
- `seller_id`: quem vendeu aquele item.

### customers / sellers
- `customer_state`, `seller_state`: UF.
- ⚠️ `customer_id` é gerado **por pedido**. O cliente real é `customer_unique_id`.

### order_reviews
- `review_score`: nota de 1 a 5.

### products
- ⚠️ Os nomes de algumas colunas vêm com erro de digitação no original (`product_name_lenght`).
- `product_weight_g` e as dimensões ajudam a explicar o frete.

## Armadilhas confirmadas (Etapa 2)
Verificadas em `notebooks/01_exploracao.ipynb`. As decisões estão em [Decisões](../Decisoes/README.md).
- [x] 8 pedidos `delivered` sem data de entrega → fora do cálculo de atraso
- [x] 1.350 pedidos postados antes da aprovação (mediana de ~17 h) e 23 entregues antes da postagem → duração da etapa = NULL
- [x] 551 pedidos com mais de uma avaliação; 814 `review_id` repetidos → 1 avaliação por pedido
- [x] `geolocation`: 261.831 linhas idênticas e várias coordenadas por CEP → 19.010 CEPs
- [x] 2016 (329 pedidos) e set–out/2018 (20 pedidos, 19 cancelados) → fora do período
- [x] 610 produtos sem categoria; 2 categorias sem tradução → `sem_categoria` e tradução manual
- [x] 775 pedidos sem nenhum item (603 indisponíveis, 164 cancelados, nenhum entregue) → não afetam a análise de entregas
- [x] A data prometida nunca tem horário → atraso comparado por data

## Qualidade (dados brutos → banco)
| Tabela | Linhas brutas | Linhas no banco | Nulos relevantes | Tratamento |
|---|---|---|---|---|
| orders | 99.441 | 99.441 | datas de etapas ainda não ocorridas | mantidos (o status explica) |
| order_items | 112.650 | 112.650 | — | — |
| customers | 99.441 | 99.441 | — | CEP com 5 dígitos |
| sellers | 3.095 | 3.095 | — | CEP com 5 dígitos |
| products | 32.951 | 32.951 | 610 sem categoria | `sem_categoria` |
| order_reviews | 99.224 | 98.673 | comentários opcionais | 1 por pedido |
| order_payments | 103.886 | 103.886 | — | — |
| geolocation | 1.000.163 | 19.010 | — | mediana de lat/lng por CEP |

Validação do ETL: 0 itens sem pedido, produto ou vendedor; 0 pedidos sem cliente; `PRAGMA foreign_key_check` sem erros.
