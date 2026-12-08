-- =====================================================================
-- Pergunta 2: Quanto tempo leva cada etapa (compra -> aprovação ->
--             postagem -> entrega)? Onde está o gargalo?
--
-- Etapas (em dias):
--   aprovacao  = aprovado em      - compra         (plataforma/pagamento)
--   postagem   = entregue à transp - aprovado em    (VENDEDOR)
--   transporte = entregue ao cliente - entregue à transp (TRANSPORTADORA)
--
-- Tempos de entrega têm cauda longa (poucos pedidos muito demorados puxam
-- a média para cima). Por isso a consulta traz média, MEDIANA e percentil 90.
-- O SQLite não tem MEDIAN(); ela é calculada com funções de janela.
-- =====================================================================

-- @nome: resumo_por_etapa
WITH entregues AS (
    SELECT *
    FROM vw_fato_pedidos
    WHERE entregue = 1
      AND no_periodo = 1
),
-- "Despivota" as colunas de etapa em linhas (etapa, dias)
etapas AS (
    SELECT 1 AS ordem, 'aprovacao'  AS etapa, dias_aprovacao  AS dias FROM entregues
    UNION ALL
    SELECT 2, 'postagem',   dias_postagem   FROM entregues
    UNION ALL
    SELECT 3, 'transporte', dias_transporte FROM entregues
    UNION ALL
    SELECT 4, 'total',      dias_total      FROM entregues
),
ordenado AS (
    SELECT
        ordem,
        etapa,
        dias,
        ROW_NUMBER() OVER (PARTITION BY etapa ORDER BY dias) AS rn,
        COUNT(*)     OVER (PARTITION BY etapa)               AS n
    FROM etapas
    WHERE dias IS NOT NULL                -- etapas inconsistentes ficam de fora
)
SELECT
    etapa,
    MAX(n)                                                          AS pedidos,
    ROUND(AVG(dias), 1)                                             AS media_dias,
    ROUND(AVG(CASE WHEN rn IN ((n + 1) / 2, (n + 2) / 2) THEN dias END), 1)
                                                                    AS mediana_dias,
    ROUND(MAX(CASE WHEN rn <= CAST(0.9 * n AS INTEGER) THEN dias END), 1)
                                                                    AS p90_dias
FROM ordenado
GROUP BY ordem, etapa
ORDER BY ordem;

-- @nome: etapas_no_prazo_vs_atrasado
-- Em que etapa os pedidos atrasados perdem tempo? Comparamos as médias
-- de cada etapa entre pedidos no prazo e atrasados.
SELECT
    CASE atrasado WHEN 1 THEN 'atrasado' ELSE 'no prazo' END       AS situacao,
    COUNT(*)                                                        AS pedidos,
    ROUND(AVG(dias_aprovacao), 1)                                   AS aprovacao_dias,
    ROUND(AVG(dias_postagem), 1)                                    AS postagem_dias,
    ROUND(AVG(dias_transporte), 1)                                  AS transporte_dias,
    ROUND(AVG(dias_total), 1)                                       AS total_dias,
    ROUND(AVG(prazo_prometido_dias), 1)                             AS prazo_prometido_dias
FROM vw_fato_pedidos
WHERE entregue = 1
  AND no_periodo = 1
GROUP BY atrasado
ORDER BY atrasado;

-- @nome: postagem_fora_do_prazo
-- O vendedor tem um prazo-limite para postar (shipping_limit_date).
-- Quando ele estoura esse prazo, quanto aumenta a chance de atraso ao cliente?
SELECT
    CASE postagem_fora_prazo WHEN 1 THEN 'postou fora do prazo'
                             ELSE 'postou no prazo' END             AS postagem,
    COUNT(*)                                                        AS pedidos,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2)              AS pct_pedidos,
    ROUND(100.0 * SUM(atrasado) / COUNT(*), 2)                      AS taxa_atraso_pct
FROM vw_fato_pedidos
WHERE entregue = 1
  AND no_periodo = 1
  AND postagem_fora_prazo IS NOT NULL
GROUP BY postagem_fora_prazo
ORDER BY postagem_fora_prazo;
