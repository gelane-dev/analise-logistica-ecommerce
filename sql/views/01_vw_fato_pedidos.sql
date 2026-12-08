-- =====================================================================
-- vw_fato_pedidos
-- Grão: 1 linha por pedido.
-- Junta o ciclo logístico, os valores e a avaliação de cada pedido.
-- Base do dashboard (Power BI) e de algumas consultas de análise.
--
-- Regras de negócio (ver docs/Dados/Metricas.md):
--   * entregue  = status 'delivered' E data de entrega preenchida
--   * atrasado  = DATA da entrega > DATA prometida. A data prometida não
--                 tem horário (sempre 00:00), por isso a comparação
--                 considera só a data.
--   * etapas com duração negativa (inconsistência de registro) = NULL
--   * no_periodo = compra entre jan/2017 e ago/2018 (meses completos)
-- =====================================================================
DROP VIEW IF EXISTS vw_fato_pedidos;

CREATE VIEW vw_fato_pedidos AS
WITH itens AS (
    -- Agrega os itens ANTES do JOIN para não multiplicar linhas do pedido
    SELECT
        i.order_id,
        COUNT(*)                     AS qtd_itens,
        COUNT(DISTINCT i.seller_id)  AS qtd_vendedores,
        SUM(i.price)                 AS valor_produtos,
        SUM(i.freight_value)         AS valor_frete,
        SUM(p.product_weight_g)      AS peso_total_g,
        MAX(i.shipping_limit_date)   AS prazo_limite_postagem,
        MIN(s.seller_state)          AS uf_vendedor_min,
        MAX(s.seller_state)          AS uf_vendedor_max
    FROM order_items i
    JOIN products p ON p.product_id = i.product_id
    JOIN sellers  s ON s.seller_id  = i.seller_id
    GROUP BY i.order_id
),
base AS (
    SELECT
        o.order_id,
        o.order_status,
        c.customer_unique_id,
        c.customer_state                                         AS uf_cliente,
        e.regiao                                                 AS regiao_cliente,
        date(o.order_purchase_timestamp)                         AS data_compra,
        strftime('%Y-%m', o.order_purchase_timestamp)           AS ano_mes,
        o.order_purchase_timestamp,
        o.order_approved_at,
        o.order_delivered_carrier_date,
        o.order_delivered_customer_date,
        o.order_estimated_delivery_date,
        CASE WHEN o.order_status = 'delivered'
              AND o.order_delivered_customer_date IS NOT NULL
             THEN 1 ELSE 0 END                                   AS entregue,
        CASE WHEN o.order_purchase_timestamp >= '2017-01-01'
              AND o.order_purchase_timestamp <  '2018-09-01'
             THEN 1 ELSE 0 END                                   AS no_periodo,
        it.qtd_itens,
        it.qtd_vendedores,
        it.valor_produtos,
        it.valor_frete,
        it.peso_total_g,
        it.prazo_limite_postagem,
        CASE WHEN it.uf_vendedor_min = c.customer_state
              AND it.uf_vendedor_max = c.customer_state
             THEN 1 ELSE 0 END                                   AS mesmo_estado,
        r.review_score
    FROM orders o
    JOIN customers c        ON c.customer_id = o.customer_id
    JOIN estados   e        ON e.uf          = c.customer_state
    LEFT JOIN itens it      ON it.order_id   = o.order_id
    LEFT JOIN order_reviews r ON r.order_id  = o.order_id
)
SELECT
    order_id,
    order_status,
    customer_unique_id,
    uf_cliente,
    regiao_cliente,
    data_compra,
    ano_mes,
    entregue,
    no_periodo,
    mesmo_estado,
    qtd_itens,
    qtd_vendedores,
    valor_produtos,
    valor_frete,
    peso_total_g,
    review_score,

    -- Promessa e cumprimento (somente pedidos entregues)
    julianday(date(order_estimated_delivery_date)) - julianday(data_compra)
                                                            AS prazo_prometido_dias,
    CASE WHEN entregue = 1 THEN
        julianday(date(order_delivered_customer_date))
      - julianday(date(order_estimated_delivery_date))
    END                                                     AS dias_vs_prometido,   -- > 0 = atraso
    CASE WHEN entregue = 1 THEN
        CASE WHEN date(order_delivered_customer_date) > date(order_estimated_delivery_date)
             THEN 1 ELSE 0 END
    END                                                     AS atrasado,

    -- Etapas do ciclo, em dias (negativos = inconsistência -> NULL)
    CASE WHEN julianday(order_approved_at) >= julianday(order_purchase_timestamp)
         THEN julianday(order_approved_at) - julianday(order_purchase_timestamp)
    END                                                     AS dias_aprovacao,
    CASE WHEN julianday(order_delivered_carrier_date) >= julianday(order_approved_at)
         THEN julianday(order_delivered_carrier_date) - julianday(order_approved_at)
    END                                                     AS dias_postagem,
    CASE WHEN entregue = 1
          AND julianday(order_delivered_customer_date) >= julianday(order_delivered_carrier_date)
         THEN julianday(order_delivered_customer_date) - julianday(order_delivered_carrier_date)
    END                                                     AS dias_transporte,
    CASE WHEN entregue = 1
         THEN julianday(order_delivered_customer_date) - julianday(order_purchase_timestamp)
    END                                                     AS dias_total,

    -- Vendedor postou depois do prazo-limite de postagem?
    CASE WHEN order_delivered_carrier_date IS NOT NULL THEN
        CASE WHEN order_delivered_carrier_date > prazo_limite_postagem THEN 1 ELSE 0 END
    END                                                     AS postagem_fora_prazo
FROM base;
