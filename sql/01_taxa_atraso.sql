-- =====================================================================
-- Pergunta 1: Qual a taxa de entregas atrasadas e como ela varia por
--             estado e por mês?
--
-- Universo: pedidos ENTREGUES (status 'delivered' + data de entrega),
--           comprados entre jan/2017 e ago/2018.
-- Atraso:   data da entrega > data prometida (ver vw_fato_pedidos).
-- Taxa:     100.0 * atrasados / entregues. O 100.0 força divisão decimal;
--           no SQLite, inteiro / inteiro trunca (1/2 = 0).
-- =====================================================================

-- @nome: geral
SELECT
    COUNT(*)                                     AS pedidos_entregues,
    SUM(atrasado)                                AS pedidos_atrasados,
    ROUND(100.0 * SUM(atrasado) / COUNT(*), 2)   AS taxa_atraso_pct
FROM vw_fato_pedidos
WHERE entregue = 1
  AND no_periodo = 1;

-- @nome: por_regiao
SELECT
    regiao_cliente                               AS regiao,
    COUNT(*)                                     AS pedidos_entregues,
    SUM(atrasado)                                AS pedidos_atrasados,
    ROUND(100.0 * SUM(atrasado) / COUNT(*), 2)   AS taxa_atraso_pct
FROM vw_fato_pedidos
WHERE entregue = 1
  AND no_periodo = 1
GROUP BY regiao_cliente
ORDER BY taxa_atraso_pct DESC;

-- @nome: por_estado
-- RANK() numera os estados do maior para o menor atraso. A coluna de volume
-- importa: em estados com poucos pedidos a taxa oscila mais.
SELECT
    RANK() OVER (ORDER BY 1.0 * SUM(atrasado) / COUNT(*) DESC) AS ranking,
    uf_cliente                                   AS uf,
    regiao_cliente                               AS regiao,
    COUNT(*)                                     AS pedidos_entregues,
    SUM(atrasado)                                AS pedidos_atrasados,
    ROUND(100.0 * SUM(atrasado) / COUNT(*), 2)   AS taxa_atraso_pct
FROM vw_fato_pedidos
WHERE entregue = 1
  AND no_periodo = 1
GROUP BY uf_cliente, regiao_cliente
ORDER BY ranking;

-- @nome: por_mes
-- Mês da COMPRA. Ajuda a ver picos sazonais (ex.: Black Friday em nov/2017).
SELECT
    ano_mes,
    COUNT(*)                                     AS pedidos_entregues,
    SUM(atrasado)                                AS pedidos_atrasados,
    ROUND(100.0 * SUM(atrasado) / COUNT(*), 2)   AS taxa_atraso_pct
FROM vw_fato_pedidos
WHERE entregue = 1
  AND no_periodo = 1
GROUP BY ano_mes
ORDER BY ano_mes;
