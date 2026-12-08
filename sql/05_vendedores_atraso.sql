-- =====================================================================
-- Pergunta 5: Quais vendedores concentram mais atrasos?
--
-- Grão: (pedido, vendedor), da view vw_fato_pedido_vendedor.
-- Duas leituras complementares:
--   * TAXA de atraso: qual vendedor atrasa com mais frequência?
--     Exige volume mínimo (HAVING): sem ele, um vendedor com 2 pedidos e
--     1 atraso aparece com 50%.
--   * VOLUME de atrasos (Pareto): poucos vendedores respondem pela maior
--     parte dos atrasos?
-- =====================================================================

-- @nome: ranking_taxa_atraso
-- Top 20 vendedores com pelo menos 50 pedidos entregues no período.
WITH por_vendedor AS (
    SELECT
        seller_id,
        uf_vendedor,
        COUNT(*)                                   AS pedidos,
        SUM(atrasado)                              AS atrasados,
        1.0 * SUM(atrasado) / COUNT(*)             AS taxa_atraso,
        AVG(postagem_fora_prazo)                   AS taxa_postagem_fora_prazo,
        AVG(review_score)                          AS nota_media
    FROM vw_fato_pedido_vendedor
    WHERE entregue = 1
      AND no_periodo = 1
    GROUP BY seller_id, uf_vendedor
    HAVING COUNT(*) >= 50
)
SELECT
    RANK() OVER (ORDER BY taxa_atraso DESC)       AS ranking,
    substr(seller_id, 1, 8)                       AS vendedor,   -- id abreviado
    uf_vendedor,
    pedidos,
    atrasados,
    ROUND(100 * taxa_atraso, 1)                   AS taxa_atraso_pct,
    ROUND(100 * taxa_postagem_fora_prazo, 1)      AS postagem_fora_prazo_pct,
    ROUND(nota_media, 2)                          AS nota_media
FROM por_vendedor
ORDER BY ranking
LIMIT 20;

-- @nome: pareto_atrasos
-- Ordena os vendedores pelo nº de atrasos e acumula a participação.
-- Pergunta: quantos vendedores (e que % deles) somam 50% e 80% dos atrasos?
-- Cuidado: vendedor grande tem mais atrasos só por vender mais. Por isso
-- comparamos com a fatia de PEDIDOS que esses mesmos vendedores atendem.
-- Se a fatia de atrasos for bem maior que a de pedidos, há concentração real.
WITH por_vendedor AS (
    SELECT
        seller_id,
        COUNT(*)      AS pedidos,
        SUM(atrasado) AS atrasados
    FROM vw_fato_pedido_vendedor
    WHERE entregue = 1
      AND no_periodo = 1
    GROUP BY seller_id
),
acumulado AS (
    SELECT
        seller_id,
        ROW_NUMBER() OVER w                                         AS posicao,
        COUNT(*)     OVER ()                                        AS total_vendedores,
        1.0 * SUM(atrasados) OVER (w ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)
            / SUM(atrasados) OVER ()                                AS pct_atrasos_acum,
        1.0 * SUM(pedidos)   OVER (w ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)
            / SUM(pedidos)   OVER ()                                AS pct_pedidos_acum
    FROM por_vendedor
    WINDOW w AS (ORDER BY atrasados DESC, seller_id)
),
cortes AS (
    SELECT 50 AS corte_pct UNION ALL SELECT 80
),
primeiro_que_atinge AS (
    -- Para cada corte, a primeira posição em que o acumulado passa do corte
    SELECT c.corte_pct, MIN(a.posicao) AS posicao
    FROM cortes c
    JOIN acumulado a ON a.pct_atrasos_acum >= c.corte_pct / 100.0
    GROUP BY c.corte_pct
)
SELECT
    p.corte_pct                                            AS pct_dos_atrasos,
    a.posicao                                              AS vendedores_necessarios,
    a.total_vendedores,
    ROUND(100.0 * a.posicao / a.total_vendedores, 1)       AS pct_dos_vendedores,
    ROUND(100.0 * a.pct_pedidos_acum, 1)                   AS pct_dos_pedidos
FROM primeiro_que_atinge p
JOIN acumulado a ON a.posicao = p.posicao
ORDER BY p.corte_pct;

-- @nome: vendedores_sem_atraso
-- Contraponto: quantos vendedores entregam (quase) sempre no prazo?
WITH por_vendedor AS (
    SELECT seller_id, COUNT(*) AS pedidos, SUM(atrasado) AS atrasados
    FROM vw_fato_pedido_vendedor
    WHERE entregue = 1
      AND no_periodo = 1
    GROUP BY seller_id
)
SELECT
    COUNT(*)                                               AS total_vendedores,
    SUM(atrasados = 0)                                     AS sem_nenhum_atraso,
    ROUND(100.0 * SUM(atrasados = 0) / COUNT(*), 1)        AS pct_sem_atraso,
    SUM(pedidos >= 50)                                     AS vendedores_50_mais_pedidos
FROM por_vendedor;
