-- =====================================================================
-- Pergunta 6 (bônus): o prazo prometido ao cliente é realista?
--
-- dias_vs_prometido = data da entrega - data prometida
--   < 0 -> chegou ANTES do prometido (folga)
--   > 0 -> atraso
-- Uma folga grande protege a taxa de atraso, mas um prazo longo exibido
-- no checkout pode fazer o cliente desistir da compra.
-- =====================================================================

-- @nome: resumo
SELECT
    COUNT(*)                                              AS pedidos_entregues,
    ROUND(AVG(prazo_prometido_dias), 1)                   AS prazo_prometido_medio,
    ROUND(AVG(dias_total), 1)                             AS prazo_real_medio,
    ROUND(AVG(-dias_vs_prometido), 1)                     AS folga_media_dias,
    ROUND(100.0 * SUM(dias_vs_prometido <= -7) / COUNT(*), 1)
                                                          AS pct_chegou_7_dias_antes_ou_mais
FROM vw_fato_pedidos
WHERE entregue = 1
  AND no_periodo = 1;

-- @nome: distribuicao
SELECT
    CASE
        WHEN dias_vs_prometido <= -15 THEN '1. 15+ dias antes'
        WHEN dias_vs_prometido <= -8  THEN '2. 8 a 14 dias antes'
        WHEN dias_vs_prometido <= -1  THEN '3. 1 a 7 dias antes'
        WHEN dias_vs_prometido =   0  THEN '4. no dia prometido'
        ELSE                               '5. atrasado'
    END                                                   AS faixa,
    COUNT(*)                                              AS pedidos,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)    AS pct
FROM vw_fato_pedidos
WHERE entregue = 1
  AND no_periodo = 1
GROUP BY faixa
ORDER BY faixa;

-- @nome: por_estado
-- Estados onde a promessa é mais "folgada" e onde ela é mais apertada.
SELECT
    uf_cliente                                            AS uf,
    COUNT(*)                                              AS pedidos,
    ROUND(AVG(prazo_prometido_dias), 1)                   AS prazo_prometido_medio,
    ROUND(AVG(dias_total), 1)                             AS prazo_real_medio,
    ROUND(AVG(-dias_vs_prometido), 1)                     AS folga_media_dias,
    ROUND(100.0 * SUM(atrasado) / COUNT(*), 2)            AS taxa_atraso_pct
FROM vw_fato_pedidos
WHERE entregue = 1
  AND no_periodo = 1
GROUP BY uf_cliente
ORDER BY folga_media_dias;
