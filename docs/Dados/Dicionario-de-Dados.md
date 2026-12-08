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

## Armadilhas conhecidas (confirmar na Etapa 2)
Hipóteses a **verificar com os dados**. Não são fatos aceitos sem checagem:
- [ ] Pedidos com status `delivered`, mas sem `order_delivered_customer_date`
- [ ] Datas fora de ordem (ex.: postagem antes da aprovação)
- [ ] `order_reviews` com mais de uma avaliação para o mesmo pedido
- [ ] `geolocation` com muitas linhas repetidas por CEP
- [ ] Meses das pontas (fim de 2016 e fim de 2018) com poucos pedidos
- [ ] Categorias de produto nulas ou sem tradução

## Qualidade (preencher na Etapa 2)
| Tabela | Linhas | Nulos relevantes | Duplicados | Observações |
|---|---|---|---|---|
| orders | | | | |
| order_items | | | | |
| order_reviews | | | | |
| … | | | | |
