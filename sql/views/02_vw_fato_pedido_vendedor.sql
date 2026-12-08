-- =====================================================================
-- vw_fato_pedido_vendedor
-- Grão: 1 linha por par (pedido, vendedor).
-- Um pedido pode ter itens de mais de um vendedor. Nesse caso, o atraso
-- do pedido é atribuído a cada vendedor envolvido, mas a postagem fora do
-- prazo é medida pelo prazo-limite do próprio vendedor.
-- =====================================================================
DROP VIEW IF EXISTS vw_fato_pedido_vendedor;

CREATE VIEW vw_fato_pedido_vendedor AS
WITH pedido_vendedor AS (
    SELECT
        order_id,
        seller_id,
        COUNT(*)                 AS qtd_itens,
        SUM(price)               AS valor_produtos,
        SUM(freight_value)       AS valor_frete,
        MAX(shipping_limit_date) AS prazo_limite_postagem
    FROM order_items
    GROUP BY order_id, seller_id
)
SELECT
    pv.order_id,
    pv.seller_id,
    s.seller_state                AS uf_vendedor,
    f.uf_cliente,
    f.data_compra,
    f.ano_mes,
    f.no_periodo,
    f.entregue,
    f.atrasado,
    f.dias_vs_prometido,
    f.review_score,
    pv.qtd_itens,
    pv.valor_produtos,
    pv.valor_frete,
    CASE WHEN o.order_delivered_carrier_date IS NOT NULL THEN
        CASE WHEN o.order_delivered_carrier_date > pv.prazo_limite_postagem THEN 1 ELSE 0 END
    END                           AS postagem_fora_prazo
FROM pedido_vendedor pv
JOIN sellers         s ON s.seller_id = pv.seller_id
JOIN orders          o ON o.order_id  = pv.order_id
JOIN vw_fato_pedidos f ON f.order_id  = pv.order_id;
