-- =====================================================================
-- Loja Aurora (FICTÍCIA) — camada SQL (SQLite)
-- Views de modelagem: transformam as tabelas brutas em uma base pronta
-- para análise. Dados fictícios gerados para demonstração.
-- =====================================================================

-- Índices para as junções e filtros mais usados
CREATE INDEX IF NOT EXISTS ix_itens_pedido   ON itens_pedido (id_pedido);
CREATE INDEX IF NOT EXISTS ix_pedidos_data   ON pedidos (data_pedido);
CREATE INDEX IF NOT EXISTS ix_pedidos_client ON pedidos (id_cliente);

-- ---------------------------------------------------------------------
-- vw_vendas: 1 linha por item de pedido, com todas as dimensões.
-- É a "tabela fato" que alimenta o dashboard.
--   receita            = valor líquido (após desconto)
--   custo_canal        = receita x taxa do canal (comissão/gateway)
--   margem_contribuicao= receita - custo do produto - custo do canal
-- ---------------------------------------------------------------------
DROP VIEW IF EXISTS vw_vendas;
CREATE VIEW vw_vendas AS
SELECT
    i.id_pedido,
    p.data_pedido,
    substr(p.data_pedido, 1, 7)                         AS mes,
    p.canal,
    p.status,
    p.id_cliente,
    c.uf,
    c.regiao,
    c.cidade,
    p.id_vendedor,
    v.vendedor,
    i.id_produto,
    pr.produto,
    pr.categoria,
    i.quantidade,
    i.valor_bruto,
    i.valor_desconto,
    i.valor_liquido                                     AS receita,
    i.custo_total                                       AS custo_produto,
    round(i.valor_liquido * ca.taxa_canal, 2)           AS custo_canal,
    round(i.valor_liquido - i.custo_total
          - i.valor_liquido * ca.taxa_canal, 2)         AS margem_contribuicao
FROM itens_pedido i
JOIN pedidos     p  ON p.id_pedido   = i.id_pedido
JOIN clientes    c  ON c.id_cliente  = p.id_cliente
JOIN vendedores  v  ON v.id_vendedor = p.id_vendedor
JOIN produtos    pr ON pr.id_produto = i.id_produto
JOIN canais      ca ON ca.canal      = p.canal;

-- ---------------------------------------------------------------------
-- vw_pedidos: 1 linha por pedido (cabeçalho + totais), útil para
-- contagem de pedidos, ticket médio e análise de clientes.
-- ---------------------------------------------------------------------
DROP VIEW IF EXISTS vw_pedidos;
CREATE VIEW vw_pedidos AS
SELECT
    p.id_pedido,
    p.data_pedido,
    substr(p.data_pedido, 1, 7)    AS mes,
    p.canal,
    p.status,
    p.id_cliente,
    c.uf,
    c.regiao,
    p.id_vendedor,
    sum(i.valor_liquido)           AS receita,
    sum(i.quantidade)              AS itens
FROM pedidos p
JOIN itens_pedido i ON i.id_pedido = p.id_pedido
JOIN clientes     c ON c.id_cliente = p.id_cliente
GROUP BY p.id_pedido;

-- ---------------------------------------------------------------------
-- vw_primeira_compra: data da 1ª compra paga de cada cliente
-- (base para novos x recorrentes).
-- ---------------------------------------------------------------------
DROP VIEW IF EXISTS vw_primeira_compra;
CREATE VIEW vw_primeira_compra AS
SELECT id_cliente, min(data_pedido) AS primeira_compra
FROM pedidos
WHERE status = 'pago'
GROUP BY id_cliente;
