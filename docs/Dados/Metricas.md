# Métricas

Toda métrica tem uma **definição escrita**: numerador, denominador e o que fica de fora. As regras estão implementadas em `sql/views/01_vw_fato_pedidos.sql`, que é a fonte única para as consultas e para o dashboard.

## Universo
- **Pedido entregue:** `order_status = 'delivered'` **e** `order_delivered_customer_date` preenchida (96.470 no total; 96.203 no período).
- **Período:** compras de 01/01/2017 a 31/08/2018 → [D005](../Decisoes/README.md#d005-período-de-análise).

## Taxa de atraso
- **Numerador:** entregues com `date(entrega) > date(prometida)`
- **Denominador:** entregues
- **Por que só a data?** A data prometida não tem horário (sempre 00:00). Com data e hora, um pedido entregue às 14h do dia prometido contaria como atraso: 8,1% em vez de 6,8%.
- **Por que os cancelados ficam de fora?** Não houve entrega para medir. O cancelamento é outro indicador.
- **Resultado:** 6,79% (6.531 de 96.203)

## Tempo por etapa (dias)
| Etapa | Cálculo | Responsável | Mediana |
|---|---|---|---|
| Aprovação | `approved_at − purchase_timestamp` | plataforma/pagamento | 0,0 |
| Postagem | `delivered_carrier_date − approved_at` | **vendedor** | 1,8 |
| Transporte | `delivered_customer_date − delivered_carrier_date` | **transportadora** | 7,1 |
| Total | `delivered_customer_date − purchase_timestamp` | — | 10,2 |
- Média **e** mediana: a distribuição tem cauda longa (média 12,5 x mediana 10,2 no total). A mediana mostra o pedido típico.
- Etapa com duração negativa → `NULL` (o pedido continua na análise).

## Frete
- Frete médio por pedido (R$) **e** frete % = `SUM(frete) / SUM(produtos)` (razão das somas).
- **Por que a razão das somas?** Ela mede o peso do frete sobre o faturamento. A média das razões daria o mesmo peso a um pedido de R$ 10 com frete de R$ 15 (150%) e a um de R$ 3.000.

## Nota x atraso
- Uma avaliação por pedido (a mais recente).
- Nota média, % de notas 1–2 e nota por faixa de atraso (0 | 1–3 | 4–7 | 8–14 | 15+ dias).

## Atraso por vendedor
- Grão (pedido, vendedor). Volume mínimo de **50 pedidos** no ranking (`HAVING`).
- **Postagem fora do prazo:** `delivered_carrier_date > MAX(shipping_limit_date)` dos itens do vendedor no pedido.
- **Pareto:** sempre comparado com a fatia de **pedidos** dos mesmos vendedores.

## Prazo prometido x real
- `dias_vs_prometido = date(entrega) − date(prometida)` (negativo = chegou antes).
