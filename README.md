# Loja Aurora — Dashboard de Vendas (demo)

> **Dados fictícios.** A Loja Aurora não existe. Todos os pedidos, clientes, produtos, vendedores e metas foram **gerados em Python com seed fixa** para demonstração. Os "resultados" abaixo são **ilustrativos**, calculados sobre esses dados fictícios.

Demo de portfólio da **Fluxa Code** que representa o pacote **Dashboard Gestão (Padrão)**: painel de 3 páginas, até 15 indicadores, filtros cruzados, script de tratamento em Python/SQL e dicionário de indicadores.

**▶ Demo ao vivo:** https://demo-dashboard-vendas-68b2fru6ab9zbjxdp99mve.streamlit.app/ · **Código:** https://github.com/Fluxa-code/demo-dashboard-vendas

![Visão geral](screenshots/01-visao-geral.png)

---

## O case

**Cliente:** Loja Aurora, e-commerce de casa e decoração, pequeno porte (fictício, demonstração).

**Problema:** as vendas ficavam espalhadas em exportações diferentes (loja virtual, marketplace e pedidos fechados no WhatsApp). O fechamento do mês era montado na mão em planilha, levava cerca de 4 horas e ninguém sabia responder com segurança qual canal dava mais margem, se a meta ia bater ou por que o lucro caía mesmo com o faturamento subindo.

**Solução:**
- Modelo de dados em **SQL (SQLite)**: tabelas de pedidos, itens, clientes, produtos, vendedores, canais e metas, com views que calculam receita líquida, custo, taxa do canal e margem de contribuição (`sql/01_modelo.sql`).
- Consultas dos KPIs versionadas e auditáveis (`sql/02_kpis.sql`): variação mensal e anual com `LAG`, curva ABC com soma acumulada em janela, novos x recorrentes, meta x realizado.
- **Dashboard web em Streamlit + Plotly** com 3 páginas (Visão geral · Produtos e canais · Clientes e regiões) e filtros de período, região, UF, canal e categoria.
- **Dicionário de indicadores** (`docs/dicionario-indicadores.md`) para que todo mundo use o mesmo número.

**Resultado (ilustrativo, sobre dados fictícios):**
- Fechamento mensal de **~4 h para ~10 min**: abrir o painel e escolher o mês.
- O painel revelou 3 problemas que a planilha escondia:
  1. **Eletroportáteis perderam ~9 p.p. de margem**: de 24,2% (jun–nov/2025) para 14,8% (jun–nov/2026). O fornecedor reajustou o custo e o preço não foi repassado. É a categoria do produto nº 1 em faturamento (Air Fryer).
  2. **Marketplace cancelou 21,5% dos pedidos em ago/2026** (a média do canal é ~5,7%) e fechou o mês com **74% da meta**. Isso aponta para problema de transportadora.
  3. **Marketplace tem a menor margem**: 31,4%, contra 43,5% no site e 44,8% no WhatsApp (últimos 12 meses), por causa da comissão de 16,5%. Isso embasa uma campanha para levar recompra ao site.
  - Bônus: um consultor dá **8,3% de desconto médio**, mais que o dobro do time (3–5%).
- Últimos 12 meses (dez/2025–nov/2026): **R$ 1,86 mi** faturados, 6.031 pedidos pagos, margem de contribuição de 39,0%.

**Prazo de referência:** 10 dias úteis · **Pacote:** Dashboard Gestão (R$ 1.200)

---

## Prints

| Visão geral | Produtos e canais | Clientes e regiões |
|---|---|---|
| ![](screenshots/01-visao-geral.png) | ![](screenshots/02-produtos-e-canais.png) | ![](screenshots/03-clientes-e-regioes.png) |

**O que tem em cada página**
1. **Visão geral:** faturamento, pedidos pagos, ticket médio, margem de contribuição, atingimento da meta e cancelamento, com variação **vs ano anterior** e **vs período anterior**. Também traz o faturamento mensal x meta x ano anterior (com Black Friday marcada), meta x realizado por canal, uma tabela do mês de referência (vs mês anterior e vs mesmo mês do ano anterior) e o ranking de consultores com margem e desconto.
2. **Produtos e canais:** top 10 produtos, curva ABC, margem por categoria mês a mês, cancelamento por canal e "para onde vai cada R$ 100" por canal (custo, comissão, margem).
3. **Clientes e regiões:** clientes ativos e novos, % de recorrência, faturamento por UF e região, novos x recorrentes por mês e frequência de compra.

---

## Como rodar

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python gerar_dados.py            # gera os CSVs fictícios em dados/ (seed fixa, sempre iguais)
python banco.py --kpis           # cria dados/aurora.db e imprime as consultas dos KPIs
streamlit run app.py             # abre o dashboard em http://localhost:8501
```

Os CSVs já vêm no repositório, então basta `streamlit run app.py`. O banco SQLite é criado automaticamente na primeira execução.

**Prints automáticos** (opcional, requer Node + Playwright e o app rodando):
```bash
node screenshots/capturar.js http://localhost:8501
```

**Publicar grátis:** suba o repositório no GitHub e, no [Streamlit Community Cloud](https://streamlit.io/cloud), aponte para `app.py`.

---

## Os dados (fictícios)

`gerar_dados.py` cria 18 meses de vendas (jun/2025 a nov/2026) de um e-commerce brasileiro de pequeno porte:

| Arquivo | Conteúdo |
|---|---|
| `pedidos.csv` | ~9,4 mil pedidos: data, hora, cliente, canal (Site, Marketplace, WhatsApp), consultor, status (pago, cancelado, devolvido) |
| `itens_pedido.csv` | ~15,5 mil itens: produto, quantidade, preço, desconto, valor líquido, custo |
| `produtos.csv` | 36 produtos em 6 categorias (Cozinha, Cama e Banho, Decoração, Organização, Iluminação, Eletroportáteis) |
| `clientes.csv` | 5 mil clientes com cidade, UF e região (27 UFs, peso maior no Sudeste) |
| `vendedores.csv` | 6 consultores (nomes fictícios) |
| `canais.csv` | taxa de cada canal (comissão do marketplace, gateway, Pix) |
| `metas_mensais.csv` | meta de faturamento por canal e mês |

Realismo embutido: crescimento de ~2% ao mês, sazonalidade (Dia das Mães, Dia dos Namorados, Dia dos Pais, inverno para Cama e Banho, festas para Decoração e Iluminação), **Black Friday** com pico de pedidos, descontos de 15–30% e migração para o marketplace, **Natal** forte até 20/12, efeito do dia da semana e recompra de clientes. Os 3 problemas do case foram plantados de propósito para o painel encontrar.

---

## Stack

- **Python 3.11+**: pandas e numpy (geração e tratamento)
- **SQL / SQLite**: modelagem em views, window functions (`LAG`, soma acumulada)
- **Streamlit**: app web, publicável grátis no Streamlit Community Cloud
- **Plotly**: gráficos interativos
- **Playwright**: prints automatizados

## Estrutura

```
demo-dashboard-vendas/
├── app.py                      # dashboard Streamlit
├── banco.py                    # cria o SQLite e roda as consultas de KPI
├── gerar_dados.py              # gera os dados fictícios (seed 42)
├── requirements.txt
├── dados/                      # CSVs gerados (+ aurora.db, ignorado no git)
├── sql/01_modelo.sql           # views de modelagem
├── sql/02_kpis.sql             # consultas dos KPIs
├── docs/dicionario-indicadores.md
├── screenshots/                # prints + script Playwright
└── .streamlit/config.toml      # tema
```

---

Feito por **Fluxa Code**: dashboards, automação de planilhas e relatórios e integração de dados para pequenas e médias empresas.
*Quer um painel assim com os dados da sua empresa? Esse é o pacote Dashboard Gestão: até 3 páginas, até 15 indicadores, 10 dias úteis.*
