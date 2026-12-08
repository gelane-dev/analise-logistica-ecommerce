-- =====================================================================
-- Pergunta 3: O frete pesa mais em quais regiões e categorias?
--
-- Duas formas de olhar o frete:
--   * em R$          -> frete médio por pedido
--   * em % do valor  -> SUM(frete) / SUM(produtos)  ("razão das somas")
-- A razão das somas mede o peso do frete sobre o faturamento. A média das
-- razões daria peso igual a um pedido de R$ 10 e a um de R$ 3.000.
-- =====================================================================

-- @nome: por_regiao
SELECT
    regiao_cliente                                          AS regiao,
    COUNT(*)                                                AS pedidos,
    ROUND(AVG(valor_produtos), 2)                           AS ticket_medio,
    ROUND(AVG(valor_frete), 2)                              AS frete_medio,
    ROUND(100.0 * SUM(valor_frete) / SUM(valor_produtos), 1) AS frete_pct_produtos,
    ROUND(AVG(dias_total), 1)                               AS prazo_medio_dias
FROM vw_fato_pedidos
WHERE entregue = 1
  AND no_periodo = 1
GROUP BY regiao_cliente
ORDER BY frete_pct_produtos DESC;

-- @nome: por_estado
SELECT
    uf_cliente                                              AS uf,
    regiao_cliente                                          AS regiao,
    COUNT(*)                                                AS pedidos,
    ROUND(AVG(valor_frete), 2)                              AS frete_medio,
    ROUND(100.0 * SUM(valor_frete) / SUM(valor_produtos), 1) AS frete_pct_produtos,
    ROUND(AVG(dias_total), 1)                               AS prazo_medio_dias
FROM vw_fato_pedidos
WHERE entregue = 1
  AND no_periodo = 1
GROUP BY uf_cliente, regiao_cliente
ORDER BY frete_pct_produtos DESC;

-- @nome: por_categoria
-- Nível de ITEM: o frete vem por item, e cada item tem uma categoria.
-- O HAVING descarta categorias com pouco volume, cuja média é instável.
WITH itens_entregues AS (
    SELECT
        i.price,
        i.freight_value,
        p.product_category_name,
        p.product_weight_g
    FROM order_items     i
    JOIN products        p ON p.product_id = i.product_id
    JOIN vw_fato_pedidos f ON f.order_id   = i.order_id
    WHERE f.entregue = 1
      AND f.no_periodo = 1
)
SELECT
    product_category_name                                   AS categoria,
    COUNT(*)                                                AS itens,
    ROUND(AVG(price), 2)                                    AS preco_medio,
    ROUND(AVG(freight_value), 2)                            AS frete_medio,
    ROUND(100.0 * SUM(freight_value) / SUM(price), 1)       AS frete_pct_preco,
    ROUND(AVG(product_weight_g) / 1000.0, 2)                AS peso_medio_kg
FROM itens_entregues
GROUP BY product_category_name
HAVING COUNT(*) >= 500
ORDER BY frete_pct_preco DESC;

-- @nome: mesmo_estado_vs_interestadual
-- Pedido em que todos os vendedores estão no mesmo estado do cliente
-- versus pedido que cruza a divisa.
SELECT
    CASE mesmo_estado WHEN 1 THEN 'mesmo estado' ELSE 'interestadual' END AS rota,
    COUNT(*)                                                AS pedidos,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)      AS pct_pedidos,
    ROUND(AVG(valor_frete), 2)                              AS frete_medio,
    ROUND(100.0 * SUM(valor_frete) / SUM(valor_produtos), 1) AS frete_pct_produtos,
    ROUND(AVG(dias_total), 1)                               AS prazo_medio_dias,
    ROUND(100.0 * SUM(atrasado) / COUNT(*), 2)              AS taxa_atraso_pct
FROM vw_fato_pedidos
WHERE entregue = 1
  AND no_periodo = 1
GROUP BY mesmo_estado
ORDER BY mesmo_estado DESC;
