-- =====================================================================
-- Loja Aurora (FICTÍCIA) — consultas dos KPIs
-- Cada bloco começa com "-- name: <nome>" e é executado por banco.py
-- (python banco.py --kpis). Regras de cálculo no docs/dicionario-indicadores.md.
-- =====================================================================

-- name: kpis_mensais
-- Faturamento, pedidos, ticket médio, margem e variações MoM / YoY.
WITH base AS (
    SELECT
        mes,
        sum(CASE WHEN status = 'pago' THEN receita END)              AS faturamento,
        sum(CASE WHEN status = 'pago' THEN margem_contribuicao END)  AS margem_rs
    FROM vw_vendas
    GROUP BY mes
),
ped AS (
    SELECT
        mes,
        count(*)                                                     AS pedidos_total,
        sum(status = 'pago')                                         AS pedidos_pagos,
        sum(status = 'cancelado')                                    AS pedidos_cancelados
    FROM vw_pedidos
    GROUP BY mes
),
meta AS (
    SELECT mes, sum(meta_faturamento) AS meta FROM metas_mensais GROUP BY mes
),
k AS (
    SELECT
        b.mes,
        round(b.faturamento, 2)                                      AS faturamento,
        p.pedidos_pagos                                              AS pedidos,
        round(b.faturamento / p.pedidos_pagos, 2)                    AS ticket_medio,
        round(100.0 * b.margem_rs / b.faturamento, 1)                AS margem_pct,
        round(100.0 * p.pedidos_cancelados / p.pedidos_total, 1)     AS cancelamento_pct,
        m.meta,
        round(100.0 * b.faturamento / m.meta, 1)                     AS atingimento_pct
    FROM base b
    JOIN ped  p ON p.mes = b.mes
    JOIN meta m ON m.mes = b.mes
)
SELECT
    *,
    round(100.0 * (faturamento / lag(faturamento, 1)  OVER (ORDER BY mes) - 1), 1) AS var_mes_anterior_pct,
    round(100.0 * (faturamento / lag(faturamento, 12) OVER (ORDER BY mes) - 1), 1) AS var_ano_anterior_pct
FROM k
ORDER BY mes;

-- name: meta_x_realizado_canal
-- Atingimento da meta por canal no mês.
SELECT
    m.mes,
    m.canal,
    m.meta_faturamento                                               AS meta,
    round(coalesce(sum(CASE WHEN v.status = 'pago' THEN v.receita END), 0), 2) AS realizado,
    round(100.0 * coalesce(sum(CASE WHEN v.status = 'pago' THEN v.receita END), 0)
          / m.meta_faturamento, 1)                                   AS atingimento_pct
FROM metas_mensais m
LEFT JOIN vw_vendas v ON v.mes = m.mes AND v.canal = m.canal
GROUP BY m.mes, m.canal
ORDER BY m.mes, m.canal;

-- name: top10_produtos_12m
-- Top 10 produtos por faturamento nos últimos 12 meses fechados.
SELECT
    produto,
    categoria,
    sum(quantidade)                                                  AS unidades,
    round(sum(receita), 2)                                           AS faturamento,
    round(100.0 * sum(margem_contribuicao) / sum(receita), 1)        AS margem_pct
FROM vw_vendas
WHERE status = 'pago'
  AND mes BETWEEN '2025-12' AND '2026-11'
GROUP BY produto, categoria
ORDER BY faturamento DESC
LIMIT 10;

-- name: curva_abc_12m
-- Curva ABC (Pareto) de produtos: A = até 80% do faturamento acumulado,
-- B = até 95%, C = restante.
WITH prod AS (
    SELECT produto, sum(receita) AS faturamento
    FROM vw_vendas
    WHERE status = 'pago' AND mes BETWEEN '2025-12' AND '2026-11'
    GROUP BY produto
),
acum AS (
    SELECT
        produto,
        faturamento,
        sum(faturamento) OVER (ORDER BY faturamento DESC
                               ROWS UNBOUNDED PRECEDING) * 1.0
            / sum(faturamento) OVER ()                               AS pct_acumulado
    FROM prod
)
SELECT
    CASE WHEN pct_acumulado <= 0.80 THEN 'A'
         WHEN pct_acumulado <= 0.95 THEN 'B'
         ELSE 'C' END                                                AS classe,
    count(*)                                                         AS produtos,
    round(sum(faturamento), 2)                                       AS faturamento
FROM acum
GROUP BY classe
ORDER BY classe;

-- name: margem_categoria_trimestre
-- Margem de contribuição (%) por categoria e trimestre.
SELECT
    categoria,
    substr(mes, 1, 4) || '-T' || ((cast(substr(mes, 6, 2) AS INTEGER) + 2) / 3) AS trimestre,
    round(100.0 * sum(margem_contribuicao) / sum(receita), 1)        AS margem_pct
FROM vw_vendas
WHERE status = 'pago'
GROUP BY categoria, trimestre
ORDER BY categoria, trimestre;

-- name: margem_por_canal_12m
-- Qual canal dá mais margem? (já descontando comissão/taxa do canal)
SELECT
    canal,
    round(sum(receita), 2)                                           AS faturamento,
    round(100.0 * sum(valor_desconto) / sum(valor_bruto), 1)         AS desconto_medio_pct,
    round(100.0 * sum(custo_canal) / sum(receita), 1)                AS taxa_canal_pct,
    round(100.0 * sum(margem_contribuicao) / sum(receita), 1)        AS margem_pct
FROM vw_vendas
WHERE status = 'pago' AND mes BETWEEN '2025-12' AND '2026-11'
GROUP BY canal
ORDER BY margem_pct DESC;

-- name: cancelamento_canal_mes
-- Taxa de cancelamento por canal e mês (em % dos pedidos).
SELECT
    mes,
    canal,
    count(*)                                                         AS pedidos,
    round(100.0 * sum(status = 'cancelado') / count(*), 1)           AS cancelamento_pct
FROM vw_pedidos
GROUP BY mes, canal
ORDER BY mes, canal;

-- name: ranking_vendedores_12m
-- Ranking de consultores: faturamento, desconto concedido e margem.
SELECT
    vendedor,
    count(DISTINCT id_pedido)                                        AS pedidos,
    round(sum(receita), 2)                                           AS faturamento,
    round(100.0 * sum(valor_desconto) / sum(valor_bruto), 1)         AS desconto_medio_pct,
    round(100.0 * sum(margem_contribuicao) / sum(receita), 1)        AS margem_pct
FROM vw_vendas
WHERE status = 'pago' AND mes BETWEEN '2025-12' AND '2026-11'
GROUP BY vendedor
ORDER BY faturamento DESC;

-- name: novos_x_recorrentes
-- Pedidos pagos de clientes novos (1ª compra no mês) x recorrentes.
SELECT
    p.mes,
    sum(p.data_pedido = f.primeira_compra)                           AS pedidos_novos,
    sum(p.data_pedido > f.primeira_compra)                           AS pedidos_recorrentes,
    round(100.0 * sum(p.data_pedido > f.primeira_compra) / count(*), 1) AS recorrencia_pct
FROM vw_pedidos p
JOIN vw_primeira_compra f ON f.id_cliente = p.id_cliente
WHERE p.status = 'pago'
GROUP BY p.mes
ORDER BY p.mes;

-- name: faturamento_uf_12m
-- Faturamento por UF e região nos últimos 12 meses.
SELECT
    regiao,
    uf,
    count(DISTINCT id_pedido)                                        AS pedidos,
    round(sum(receita), 2)                                           AS faturamento,
    round(sum(receita) / count(DISTINCT id_pedido), 2)               AS ticket_medio
FROM vw_vendas
WHERE status = 'pago' AND mes BETWEEN '2025-12' AND '2026-11'
GROUP BY regiao, uf
ORDER BY faturamento DESC;
