# Dicionário de indicadores — Loja Aurora (dados fictícios)

Entregável padrão do pacote **Dashboard Gestão**: 1 página explicando cada KPI, para que todo mundo na empresa use o mesmo número.

| Indicador | Definição | Fórmula | Onde |
|---|---|---|---|
| Faturamento | Receita líquida (após descontos) de pedidos **pagos** | `Σ valor_liquido` onde `status = 'pago'` | Visão geral |
| Pedidos pagos | Pedidos com status pago | `COUNT(DISTINCT id_pedido)` pagos | Visão geral |
| Ticket médio | Valor médio por pedido pago | Faturamento ÷ Pedidos pagos | Visão geral |
| Margem de contribuição (%) | Quanto sobra da venda depois do custo do produto e da taxa do canal | (Receita − custo do produto − taxa do canal) ÷ Receita | Visão geral, Produtos |
| Taxa do canal | Comissão do marketplace (16,5%), gateway do site (4,5%), link de pagamento/Pix do WhatsApp (2,0%) | Receita × taxa do canal | Produtos e canais |
| Meta | Meta mensal de faturamento **por canal** (tabela `metas_mensais`) | — | Visão geral |
| Atingimento da meta | Realizado ÷ meta. Só é exibido sem filtro de região, UF ou categoria (a meta não existe nesses recortes) | Faturamento ÷ Σ meta | Visão geral |
| Cancelamento (%) | Pedidos cancelados sobre todos os pedidos do período | Cancelados ÷ Total de pedidos | Visão geral, Produtos |
| Var. vs ano anterior | Mesmo período deslocado 12 meses (valores em %; percentuais em p.p.) | Atual ÷ Ano anterior − 1 | Cards e mês de referência |
| Var. vs período anterior | Período imediatamente anterior, de mesmo tamanho | Atual ÷ Anterior − 1 | Cards |
| Curva ABC | A = produtos que somam até 80% do faturamento; B = até 95%; C = restante | % acumulado do faturamento | Produtos e canais |
| Cliente novo | Pedido feito na data da 1ª compra paga do cliente | `data_pedido = primeira_compra` | Clientes |
| Pedidos de recorrentes (%) | Pedidos pagos de clientes que já tinham comprado antes | Recorrentes ÷ Pedidos pagos | Clientes |
| Frequência de compra | Distribuição de clientes por nº de pedidos pagos no histórico | `COUNT(pedidos)` por cliente | Clientes |

Regras gerais:
- Cancelados e devolvidos **não** entram no faturamento.
- Mês = mês da data do pedido.
- As consultas SQL equivalentes estão em `sql/02_kpis.sql`.
