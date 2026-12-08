-- =====================================================================
-- Pergunta 4: Atraso na entrega derruba a nota de avaliação? Quanto?
--
-- Nota: review_score (1 a 5), uma avaliação por pedido (a mais recente).
-- Além da média, olhamos a % de notas 1-2 ("detratores"): a média esconde
-- a mudança na distribuição das notas.
-- O teste estatístico (Mann-Whitney) está em notebooks/02_analise.ipynb.
-- =====================================================================

-- @nome: no_prazo_vs_atrasado
SELECT
    CASE atrasado WHEN 1 THEN 'atrasado' ELSE 'no prazo' END       AS situacao,
    COUNT(*)                                                        AS pedidos_avaliados,
    ROUND(AVG(review_score), 2)                                     AS nota_media,
    ROUND(100.0 * SUM(review_score <= 2) / COUNT(*), 1)             AS pct_notas_1_2,
    ROUND(100.0 * SUM(review_score = 5) / COUNT(*), 1)              AS pct_nota_5
FROM vw_fato_pedidos
WHERE entregue = 1
  AND no_periodo = 1
  AND review_score IS NOT NULL
GROUP BY atrasado
ORDER BY atrasado;

-- @nome: por_faixa_de_atraso
-- A nota piora quanto maior o atraso? Faixas criadas com CASE.
WITH faixas AS (
    SELECT
        review_score,
        CASE
            WHEN dias_vs_prometido <= 0  THEN '0. no prazo'
            WHEN dias_vs_prometido <= 3  THEN '1. 1 a 3 dias'
            WHEN dias_vs_prometido <= 7  THEN '2. 4 a 7 dias'
            WHEN dias_vs_prometido <= 14 THEN '3. 8 a 14 dias'
            ELSE                              '4. 15+ dias'
        END AS faixa_atraso
    FROM vw_fato_pedidos
    WHERE entregue = 1
      AND no_periodo = 1
      AND review_score IS NOT NULL
)
SELECT
    faixa_atraso,
    COUNT(*)                                                        AS pedidos_avaliados,
    ROUND(AVG(review_score), 2)                                     AS nota_media,
    ROUND(100.0 * SUM(review_score <= 2) / COUNT(*), 1)             AS pct_notas_1_2
FROM faixas
GROUP BY faixa_atraso
ORDER BY faixa_atraso;

-- @nome: distribuicao_notas
-- Distribuição completa das notas: % de cada nota dentro de cada grupo.
SELECT
    CASE atrasado WHEN 1 THEN 'atrasado' ELSE 'no prazo' END       AS situacao,
    review_score                                                    AS nota,
    COUNT(*)                                                        AS pedidos,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (PARTITION BY atrasado), 1)
                                                                    AS pct_no_grupo
FROM vw_fato_pedidos
WHERE entregue = 1
  AND no_periodo = 1
  AND review_score IS NOT NULL
GROUP BY atrasado, review_score
ORDER BY atrasado, review_score;
