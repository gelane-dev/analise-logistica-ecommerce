# Métricas

Toda métrica precisa de uma **definição escrita**: o que entra no numerador, o que entra no denominador e o que fica de fora. Em entrevista, essa é uma das primeiras perguntas: "como você calculou isso?".

> Os campos marcados com ❓ são **decisões minhas**, a tomar com base no que eu encontrar na Etapa 2.

## Taxa de atraso
- **Numerador:** pedidos entregues com `order_delivered_customer_date` > `order_estimated_delivery_date`
- **Denominador:** pedidos entregues (status `delivered` **e** com data de entrega)
- ❓ Comparar só a **data** ou data e hora? (O prazo estimado vem sem hora. O que isso muda?)
- ❓ Pedidos cancelados entram? Por quê?

## Tempo por etapa (em dias)
| Etapa | Cálculo | Responsável |
|---|---|---|
| Aprovação | `approved_at − purchase_timestamp` | pagamento/plataforma |
| Postagem | `delivered_carrier_date − approved_at` | **vendedor** |
| Transporte | `delivered_customer_date − delivered_carrier_date` | **transportadora** |
| Total | `delivered_customer_date − purchase_timestamp` | — |
- ❓ Média ou mediana? (Dica: tempos de entrega têm cauda longa. Olhe a distribuição antes de decidir.)
- ❓ O que fazer com tempos negativos?

## Frete
- Frete médio por pedido (R$) **e** frete como % do preço dos produtos
- ❓ A % deve ser calculada pela média das razões ou pela razão das somas? Os resultados são diferentes. Qual responde melhor à pergunta?

## Nota x atraso
- Nota média de pedidos no prazo x atrasados
- Nota média por **faixa de atraso** (ex.: no prazo, 1–3 dias, 4–7, 8–14, 15+)
- ❓ Pedido com várias reviews: qual considerar?

## Atraso por vendedor
- Taxa de atraso **e** volume de pedidos por vendedor
- ❓ Volume mínimo para entrar no ranking (`HAVING`)? Um vendedor com 2 pedidos e 1 atraso tem "50% de atraso".
- % de itens postados depois do `shipping_limit_date`

## Prazo prometido x real
- Dias entre a entrega real e a prometida (negativo = chegou antes)
