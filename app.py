"""
Dashboard de Vendas — Loja Aurora (empresa e dados FICTÍCIOS)
Demo de portfólio da Fluxa Code · pacote "Dashboard Gestão" (Padrão).

    streamlit run app.py
"""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from banco import consultar

st.set_page_config(
    page_title="Loja Aurora · Dashboard de Vendas (demo)",
    page_icon=":material/insights:",
    layout="wide",
)

# ----------------------------------------------------------------------------
# Identidade visual
# ----------------------------------------------------------------------------
AZUL = "#2563EB"
AZUL_CLARO = "#BFD3FB"
CINZA = "#94A3B8"
VERDE = "#16A34A"
VERMELHO = "#DC2626"
AMBAR = "#F59E0B"
CORES_CANAL = {"Site": "#2563EB", "Marketplace": "#F59E0B", "WhatsApp": "#16A34A"}
CORES_CATEGORIA = {
    "Cozinha": "#2563EB", "Cama e Banho": "#0EA5E9", "Decoração": "#8B5CF6",
    "Organização": "#14B8A6", "Iluminação": "#F59E0B", "Eletroportáteis": "#DC2626",
}
CORES_REGIAO = {"Sudeste": "#2563EB", "Sul": "#0EA5E9", "Nordeste": "#F59E0B",
                "Centro-Oeste": "#14B8A6", "Norte": "#8B5CF6"}
MESES_PT = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]

st.markdown(
    """
    <style>
    .block-container {padding-top: 1.6rem; padding-bottom: 1rem;}
    .kpi {background:#FFFFFF; border:1px solid #E2E8F0; border-radius:12px;
          padding:14px 16px 12px 16px; height:100%;
          box-shadow: 0 1px 2px rgba(15,23,42,.04);}
    .kpi .rot {font-size:.74rem; white-space:nowrap; color:#64748B; font-weight:600;
               text-transform:uppercase; letter-spacing:.03em;}
    .kpi .val {font-size:1.65rem; font-weight:700; color:#0F172A; margin:2px 0 6px 0;
               white-space:nowrap;}
    .kpi .d {font-size:.76rem; color:#64748B; line-height:1.5; white-space:nowrap;}
    .kpi .pos {color:#16A34A; font-weight:600;}
    .kpi .neg {color:#DC2626; font-weight:600;}
    .kpi .neu {color:#64748B; font-weight:600;}
    .selo {display:inline-block; background:#FEF3C7; color:#92400E; border:1px solid #FCD34D;
           border-radius:999px; padding:2px 10px; font-size:.75rem; font-weight:600;
           vertical-align:middle; margin-left:8px;}
    .sub {color:#64748B; margin-top:-6px; font-size:.95rem;}
    .rodape {color:#94A3B8; font-size:.78rem; text-align:center; margin-top:28px;
             border-top:1px solid #E2E8F0; padding-top:10px;}
    h3 {font-size:1.05rem !important; margin-bottom:.2rem !important;}
    </style>
    """,
    unsafe_allow_html=True,
)


# ----------------------------------------------------------------------------
# Formatação pt-BR
# ----------------------------------------------------------------------------
def num(v: float, casas: int = 0) -> str:
    s = f"{v:,.{casas}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def brl(v: float, casas: int = 0) -> str:
    return f"R$ {num(v, casas)}"


def brl_curto(v: float) -> str:
    if abs(v) >= 1_000_000:
        return f"R$ {num(v / 1_000_000, 2)} mi"
    if abs(v) >= 1_000:
        return f"R$ {num(v / 1_000, 1)} mil"
    return brl(v)


def rotulo_mes(m: str, ano_longo: bool = False) -> str:
    a, mm = m.split("-")
    return f"{MESES_PT[int(mm) - 1]}/{a if ano_longo else a[2:]}"


def desloca_mes(m: str, n: int) -> str:
    p = pd.Period(m, freq="M") + n
    return str(p)


def layout(fig: go.Figure, altura: int = 340, legenda: bool = True) -> go.Figure:
    fig.update_layout(
        template="plotly_white",
        height=altura,
        margin=dict(l=8, r=8, t=30, b=8),
        separators=",.",
        font=dict(family="Inter, Segoe UI, Roboto, sans-serif", size=12, color="#334155"),
        showlegend=legenda,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, title=None),
        hoverlabel=dict(bgcolor="white", font_size=12),
    )
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="#EEF2F7")
    return fig


# ----------------------------------------------------------------------------
# Dados (camada SQL -> pandas)
# ----------------------------------------------------------------------------
@st.cache_data(show_spinner="Carregando dados...")
def carregar() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    vendas = consultar("SELECT * FROM vw_vendas")
    metas = consultar("SELECT mes, canal, meta_faturamento FROM metas_mensais")
    primeira = consultar("SELECT id_cliente, primeira_compra FROM vw_primeira_compra")
    vendas = vendas.merge(primeira, on="id_cliente", how="left")
    vendas["cliente_novo"] = vendas["data_pedido"] == vendas["primeira_compra"]
    return vendas, metas, primeira


vendas, metas, primeira = carregar()
MESES = sorted(vendas["mes"].unique())


# ----------------------------------------------------------------------------
# Filtros
# ----------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### Filtros")
    ini_padrao = MESES[-6] if len(MESES) >= 6 else MESES[0]
    periodo = st.select_slider(
        "Período",
        options=MESES,
        value=(ini_padrao, MESES[-1]),
        format_func=rotulo_mes,
    )
    regioes = st.multiselect("Região", sorted(vendas["regiao"].unique()), placeholder="Todas")
    ufs_disp = sorted(vendas.loc[vendas["regiao"].isin(regioes), "uf"].unique()) if regioes \
        else sorted(vendas["uf"].unique())
    ufs = st.multiselect("UF", ufs_disp, placeholder="Todas")
    canais = st.multiselect("Canal", list(CORES_CANAL), placeholder="Todos")
    categorias = st.multiselect("Categoria", list(CORES_CATEGORIA), placeholder="Todas")
    st.divider()
    st.caption(
        "Faturamento considera apenas pedidos **pagos** (sem cancelados e devolvidos). "
        "Margem = margem de contribuição (receita − custo do produto − taxa do canal). "
        "Detalhes no dicionário de indicadores do repositório."
    )
    st.caption("**Dados fictícios** gerados em Python para demonstração.")


def filtra_dims(df: pd.DataFrame) -> pd.DataFrame:
    """Aplica todos os filtros, exceto o de período."""
    m = pd.Series(True, index=df.index)
    if regioes:
        m &= df["regiao"].isin(regioes)
    if ufs:
        m &= df["uf"].isin(ufs)
    if canais:
        m &= df["canal"].isin(canais)
    if categorias:
        m &= df["categoria"].isin(categorias)
    return df[m]


def meses_entre(a: str, b: str) -> list[str]:
    return [str(p) for p in pd.period_range(a, b, freq="M")]


base = filtra_dims(vendas)
meses_sel = meses_entre(*periodo)
n_meses = len(meses_sel)
df = base[base["mes"].isin(meses_sel)]
pagos = df[df["status"] == "pago"]
meta_aplica = not (regioes or ufs or categorias)  # metas são definidas por canal


def metas_de(meses: list[str]) -> float:
    m = metas[metas["mes"].isin(meses)]
    if canais:
        m = m[m["canal"].isin(canais)]
    return float(m["meta_faturamento"].sum())


def kpis(meses: list[str]) -> dict | None:
    """KPIs de um conjunto de meses (com os filtros de dimensão aplicados)."""
    if not set(meses).issubset(MESES):
        return None
    d = base[base["mes"].isin(meses)]
    p = d[d["status"] == "pago"]
    fat = p["receita"].sum()
    n_ped = p["id_pedido"].nunique()
    n_tot = d["id_pedido"].nunique()
    n_canc = d.loc[d["status"] == "cancelado", "id_pedido"].nunique()
    meta = metas_de(meses)
    return {
        "faturamento": fat,
        "pedidos": n_ped,
        "ticket": fat / n_ped if n_ped else 0,
        "margem": 100 * p["margem_contribuicao"].sum() / fat if fat else 0,
        "atingimento": 100 * fat / meta if (meta and meta_aplica) else None,
        "cancelamento": 100 * n_canc / n_tot if n_tot else 0,
    }


atual = kpis(meses_sel)
ano_ant = kpis([desloca_mes(m, -12) for m in meses_sel])
per_ant = kpis([desloca_mes(m, -n_meses) for m in meses_sel])


def delta_html(chave: str, ref: dict | None, rotulo: str, pp: bool = False, inverso: bool = False) -> str:
    if ref is None or ref.get(chave) in (None, 0) or atual.get(chave) is None:
        return f'<span class="neu">—</span> {rotulo}'
    if pp:
        dv = atual[chave] - ref[chave]
        dv = round(dv, 1) + 0.0
        txt = f"{'+' if dv >= 0 else ''}{num(dv, 1)} p.p."
    else:
        dv = round(100 * (atual[chave] / ref[chave] - 1), 1) + 0.0
        txt = f"{'+' if dv >= 0 else ''}{num(dv, 1)}%"
    bom = dv < 0 if inverso else dv > 0
    cls = "neu" if abs(dv) < 0.05 else ("pos" if bom else "neg")
    seta = "▲" if dv > 0 else ("▼" if dv < 0 else "•")
    return f'<span class="{cls}">{seta} {txt}</span> {rotulo}'


def card(col, rotulo: str, valor: str, chave: str, pp: bool = False, inverso: bool = False, extra: str = ""):
    rot_per = "vs período ant." if n_meses > 1 else "vs mês ant."
    col.markdown(
        f"""<div class="kpi"><div class="rot">{rotulo}</div><div class="val">{valor}</div>
        <div class="d">{delta_html(chave, ano_ant, "vs ano ant.", pp, inverso)}<br>
        {delta_html(chave, per_ant, rot_per, pp, inverso)}{extra}</div></div>""",
        unsafe_allow_html=True,
    )


# ----------------------------------------------------------------------------
# Cabeçalho
# ----------------------------------------------------------------------------
st.markdown(
    '## Loja Aurora · Dashboard de Vendas <span class="selo">DADOS FICTÍCIOS</span>',
    unsafe_allow_html=True,
)
filtros_txt = []
for nome, val in (("Região", regioes), ("UF", ufs), ("Canal", canais), ("Categoria", categorias)):
    if val:
        filtros_txt.append(f"{nome}: {', '.join(val)}")
st.markdown(
    f'<div class="sub">E-commerce de casa e decoração · período '
    f'<b>{rotulo_mes(periodo[0], True)} a {rotulo_mes(periodo[1], True)}</b> ({n_meses} '
    f'{"mês" if n_meses == 1 else "meses"})'
    f'{" · " + " · ".join(filtros_txt) if filtros_txt else " · todas as regiões, canais e categorias"}</div>',
    unsafe_allow_html=True,
)
st.write("")

if pagos.empty:
    st.warning("Nenhuma venda para os filtros selecionados.")
    st.stop()

aba1, aba2, aba3 = st.tabs(["Visão geral", "Produtos e canais", "Clientes e regiões"])

# ============================================================================
# ABA 1 — VISÃO GERAL
# ============================================================================
with aba1:
    c = st.columns(6)
    card(c[0], "Faturamento", brl_curto(atual["faturamento"]), "faturamento")
    card(c[1], "Pedidos pagos", num(atual["pedidos"]), "pedidos")
    card(c[2], "Ticket médio", brl(atual["ticket"]), "ticket")
    card(c[3], "Margem contrib.", f"{num(atual['margem'], 1)}%", "margem", pp=True)
    if atual["atingimento"] is not None:
        card(c[4], "Meta atingida", f"{num(atual['atingimento'], 1)}%", "atingimento", pp=True,
             extra=f"<br>Meta: {brl_curto(metas_de(meses_sel))}")
    else:
        c[4].markdown(
            '<div class="kpi"><div class="rot">Meta atingida</div><div class="val">—</div>'
            '<div class="d">Metas são definidas por canal.<br>Remova filtros de região, UF '
            'e categoria para ver.</div></div>', unsafe_allow_html=True)
    card(c[5], "Cancelamento", f"{num(atual['cancelamento'], 1)}%", "cancelamento", pp=True, inverso=True)

    st.write("")
    col_a, col_b = st.columns([1.7, 1])

    # --- Evolução mensal: todos os meses, período selecionado destacado -----
    with col_a:
        st.markdown("### Faturamento mensal x meta")
        mensal = (base[base["status"] == "pago"].groupby("mes")["receita"].sum()
                  .reindex(MESES, fill_value=0).reset_index())
        mensal["rot"] = mensal["mes"].map(rotulo_mes)
        mensal["meta"] = [metas_de([m]) for m in mensal["mes"]]
        mensal["ano_ant"] = [mensal.set_index("mes")["receita"].get(desloca_mes(m, -12)) for m in mensal["mes"]]
        cores = [AZUL if m in meses_sel else AZUL_CLARO for m in mensal["mes"]]
        fig = go.Figure()
        fig.add_bar(x=mensal["rot"], y=mensal["receita"], marker_color=cores, name="Faturamento",
                    hovertemplate="%{x}<br>Faturamento: R$ %{y:,.0f}<extra></extra>")
        if meta_aplica:
            fig.add_scatter(x=mensal["rot"], y=mensal["meta"], name="Meta", mode="lines+markers",
                            line=dict(color=AMBAR, width=2, dash="dot"), marker=dict(size=5),
                            hovertemplate="%{x}<br>Meta: R$ %{y:,.0f}<extra></extra>")
        fig.add_scatter(x=mensal["rot"], y=mensal["ano_ant"], name="Mesmo mês, ano anterior",
                        mode="lines", line=dict(color=CINZA, width=1.5),
                        hovertemplate="%{x}<br>Ano anterior: R$ %{y:,.0f}<extra></extra>")
        for m_bf in ("2025-11", "2026-11"):
            if m_bf in MESES:
                y = float(mensal.loc[mensal["mes"] == m_bf, "receita"].iloc[0])
                fig.add_annotation(x=rotulo_mes(m_bf), y=y, text="Black Friday", showarrow=True,
                                   arrowhead=0, ay=-28, font=dict(size=10, color="#475569"))
        fig.update_yaxes(tickprefix="R$ ", tickformat=",.0f")
        st.plotly_chart(layout(fig, 360), width="stretch", config={"displayModeBar": False})
        st.caption("Barras escuras = período selecionado. Os demais filtros se aplicam a todo o gráfico.")

    # --- Meta x realizado por canal ----------------------------------------
    with col_b:
        st.markdown("### Meta x realizado por canal")
        if meta_aplica:
            real_c = pagos.groupby("canal")["receita"].sum()
            mt = metas[metas["mes"].isin(meses_sel)].groupby("canal")["meta_faturamento"].sum()
            tab = pd.DataFrame({"realizado": real_c, "meta": mt}).fillna(0)
            if canais:
                tab = tab.loc[tab.index.isin(canais)]
            tab["ating"] = 100 * tab["realizado"] / tab["meta"]
            tab = tab.sort_values("realizado")
            fig = go.Figure()
            fig.add_bar(y=tab.index, x=tab["meta"], orientation="h", name="Meta",
                        marker_color="#E2E8F0", width=0.75,
                        hovertemplate="%{y}<br>Meta: R$ %{x:,.0f}<extra></extra>")
            fig.add_bar(y=tab.index, x=tab["realizado"], orientation="h", name="Realizado",
                        marker_color=[CORES_CANAL[cn] for cn in tab.index], width=0.4,
                        text=[f"{num(v, 1)}%" for v in tab["ating"]], textposition="outside",
                        hovertemplate="%{y}<br>Realizado: R$ %{x:,.0f}<extra></extra>")
            fig.update_layout(barmode="overlay")
            fig.update_xaxes(tickprefix="R$ ", tickformat=",.0f", range=[0, tab[["meta", "realizado"]].max().max() * 1.22])
            st.plotly_chart(layout(fig, 360), width="stretch", config={"displayModeBar": False})
            st.caption("Barra cinza = meta; barra colorida = realizado; % = atingimento.")
        else:
            st.info("As metas são definidas por canal. Remova os filtros de região, UF e categoria "
                    "para comparar meta x realizado.")

    # --- Mês de referência: MoM e YoY --------------------------------------
    col_c, col_d = st.columns([1, 1])
    with col_c:
        ref = periodo[1]
        st.markdown(f"### Mês de referência: {rotulo_mes(ref, True)}")
        k_ref = kpis([ref])
        k_mom = kpis([desloca_mes(ref, -1)])
        k_yoy = kpis([desloca_mes(ref, -12)])

        def var(chave: str, outro: dict | None, pp: bool = False) -> str:
            if outro is None or outro[chave] in (None, 0) or k_ref[chave] is None:
                return "—"
            if pp:
                v = round(k_ref[chave] - outro[chave], 1) + 0.0
                return f"{'+' if v >= 0 else ''}{num(v, 1)} p.p."
            v = round(100 * (k_ref[chave] / outro[chave] - 1), 1) + 0.0
            return f"{'+' if v >= 0 else ''}{num(v, 1)}%"

        linhas = [
            ("Faturamento", brl(k_ref["faturamento"]), var("faturamento", k_mom), var("faturamento", k_yoy)),
            ("Pedidos pagos", num(k_ref["pedidos"]), var("pedidos", k_mom), var("pedidos", k_yoy)),
            ("Ticket médio", brl(k_ref["ticket"], 2), var("ticket", k_mom), var("ticket", k_yoy)),
            ("Margem de contribuição", f"{num(k_ref['margem'], 1)}%", var("margem", k_mom, True), var("margem", k_yoy, True)),
            ("Atingimento da meta", "—" if k_ref["atingimento"] is None else f"{num(k_ref['atingimento'], 1)}%",
             var("atingimento", k_mom, True), var("atingimento", k_yoy, True)),
            ("Cancelamento", f"{num(k_ref['cancelamento'], 1)}%", var("cancelamento", k_mom, True), var("cancelamento", k_yoy, True)),
        ]
        st.dataframe(
            pd.DataFrame(linhas, columns=["Indicador", rotulo_mes(ref, True), "vs mês anterior", "vs ano anterior"]),
            hide_index=True, width="stretch",
        )

    # --- Ranking de vendedores ---------------------------------------------
    with col_d:
        st.markdown("### Ranking de consultores")
        vend = pagos.groupby("vendedor").agg(
            faturamento=("receita", "sum"), margem=("margem_contribuicao", "sum"),
            bruto=("valor_bruto", "sum"), desconto=("valor_desconto", "sum"),
            pedidos=("id_pedido", "nunique"),
        )
        vend["margem_pct"] = 100 * vend["margem"] / vend["faturamento"]
        vend["desc_pct"] = 100 * vend["desconto"] / vend["bruto"]
        vend = vend.sort_values("faturamento")
        fig = go.Figure(go.Bar(
            y=vend.index, x=vend["faturamento"], orientation="h",
            marker=dict(color=vend["margem_pct"], colorscale=[[0, "#FCA5A5"], [0.5, "#FDE68A"], [1, "#86EFAC"]],
                        colorbar=dict(title="Margem %", thickness=10, len=0.9)),
            text=[f"{brl_curto(f)} · desc. {num(d, 1)}%" for f, d in zip(vend["faturamento"], vend["desc_pct"])],
            textposition="auto", insidetextanchor="start",
            customdata=vend[["margem_pct", "desc_pct", "pedidos"]],
            hovertemplate="%{y}<br>Faturamento: R$ %{x:,.0f}<br>Margem: %{customdata[0]:.1f}%"
                          "<br>Desconto médio: %{customdata[1]:.1f}%<br>Pedidos: %{customdata[2]}<extra></extra>",
        ))
        fig.update_xaxes(tickprefix="R$ ", tickformat=",.0f")
        st.plotly_chart(layout(fig, 300, legenda=False), width="stretch", config={"displayModeBar": False})
        st.caption("Cor = margem de contribuição; texto = desconto médio concedido.")

# ============================================================================
# ABA 2 — PRODUTOS E CANAIS
# ============================================================================
with aba2:
    col_a, col_b = st.columns(2)

    with col_a:
        st.markdown("### Top 10 produtos por faturamento")
        prod = pagos.groupby(["produto", "categoria"]).agg(
            faturamento=("receita", "sum"), unidades=("quantidade", "sum"),
            margem=("margem_contribuicao", "sum")).reset_index()
        prod["margem_pct"] = 100 * prod["margem"] / prod["faturamento"]
        top = prod.nlargest(10, "faturamento").sort_values("faturamento")
        fig = px.bar(top, x="faturamento", y="produto", color="categoria", orientation="h",
                     color_discrete_map=CORES_CATEGORIA,
                     custom_data=["unidades", "margem_pct"],
                     text=[f"margem {num(m, 1)}%" for m in top["margem_pct"]])
        fig.update_traces(textposition="inside", insidetextanchor="end", textfont_size=11,
                          hovertemplate="%{y}<br>R$ %{x:,.0f}<br>%{customdata[0]} un. · margem %{customdata[1]:.1f}%<extra></extra>")
        fig.update_layout(yaxis=dict(categoryorder="total ascending", title=None), xaxis_title=None)
        fig.update_xaxes(tickprefix="R$ ", tickformat=",.0f")
        st.plotly_chart(layout(fig, 380), width="stretch", config={"displayModeBar": False})

    with col_b:
        st.markdown("### Curva ABC de produtos")
        abc = prod.sort_values("faturamento", ascending=False).reset_index(drop=True)
        abc["acum"] = 100 * abc["faturamento"].cumsum() / abc["faturamento"].sum()
        abc["classe"] = pd.cut(abc["acum"], [0, 80, 95, 100.0001], labels=["A", "B", "C"], include_lowest=True)
        cor_abc = {"A": AZUL, "B": "#60A5FA", "C": "#CBD5E1"}
        fig = go.Figure()
        fig.add_bar(x=abc.index + 1, y=abc["faturamento"], marker_color=[cor_abc[c] for c in abc["classe"]],
                    customdata=abc[["produto", "classe"]], name="Faturamento",
                    hovertemplate="#%{x} %{customdata[0]}<br>Classe %{customdata[1]} · R$ %{y:,.0f}<extra></extra>")
        fig.add_scatter(x=abc.index + 1, y=abc["acum"], yaxis="y2", mode="lines", name="% acumulado",
                        line=dict(color="#0F172A", width=2),
                        hovertemplate="#%{x}: %{y:.1f}% acumulado<extra></extra>")
        fig.update_layout(yaxis2=dict(overlaying="y", side="right", range=[0, 105], ticksuffix="%", showgrid=False,
                                      tickvals=[0, 20, 40, 60, 80, 95, 100]),
                          xaxis_title="Produtos (ordenados por faturamento)")
        fig.update_layout(yaxis=dict(tickprefix="R$ ", tickformat=",.0f"))
        for lim in (80, 95):
            fig.add_hline(y=lim, yref="y2", line=dict(color=CINZA, dash="dot", width=1))
        st.plotly_chart(layout(fig, 340), width="stretch", config={"displayModeBar": False})
        resumo = abc.groupby("classe", observed=True).agg(produtos=("produto", "count"), fat=("faturamento", "sum"))
        tot = resumo["fat"].sum()
        st.caption(" · ".join(
            f"**Classe {cl}**: {int(r.produtos)} produtos, {num(100 * r.fat / tot, 0)}% do faturamento"
            for cl, r in resumo.iterrows()))

    col_c, col_d = st.columns(2)

    with col_c:
        st.markdown("### Margem de contribuição por categoria (mensal)")
        mc = (base[base["status"] == "pago"].groupby(["mes", "categoria"])
              .agg(r=("receita", "sum"), m=("margem_contribuicao", "sum")).reset_index())
        mc["margem_pct"] = 100 * mc["m"] / mc["r"]
        mc["rot"] = mc["mes"].map(rotulo_mes)
        fig = go.Figure()
        for cat, g in mc.groupby("categoria"):
            destaque = cat == "Eletroportáteis"
            fig.add_scatter(x=g["rot"], y=g["margem_pct"], name=cat, mode="lines",
                            line=dict(color=CORES_CATEGORIA[cat], width=3 if destaque else 1.5),
                            opacity=1 if destaque else 0.55,
                            hovertemplate=f"{cat}<br>%{{x}}: %{{y:.1f}}%<extra></extra>")
        fig.update_xaxes(categoryorder="array", categoryarray=[rotulo_mes(m) for m in MESES])
        fig.update_yaxes(ticksuffix="%")
        st.plotly_chart(layout(fig, 340), width="stretch", config={"displayModeBar": False})

    with col_d:
        st.markdown("### Taxa de cancelamento por canal (mensal)")
        pe = base.drop_duplicates("id_pedido")[["mes", "canal", "status", "id_pedido"]]
        cc = pe.groupby(["mes", "canal"]).agg(
            pedidos=("id_pedido", "count"),
            canc=("status", lambda s: (s == "cancelado").sum())).reset_index()
        cc["taxa"] = 100 * cc["canc"] / cc["pedidos"]
        cc["rot"] = cc["mes"].map(rotulo_mes)
        fig = px.line(cc, x="rot", y="taxa", color="canal", color_discrete_map=CORES_CANAL, markers=True,
                      custom_data=["pedidos", "canc"])
        fig.update_traces(marker_size=5,
                          hovertemplate="%{x}<br>%{y:.1f}% (%{customdata[1]} de %{customdata[0]} pedidos)<extra></extra>")
        fig.update_xaxes(categoryorder="array", categoryarray=[rotulo_mes(m) for m in MESES], title=None)
        fig.update_yaxes(ticksuffix="%", title=None)
        st.plotly_chart(layout(fig, 340), width="stretch", config={"displayModeBar": False})

    st.markdown("### Para onde vai cada R$ 100 vendidos, por canal")
    comp = pagos.groupby("canal").agg(r=("receita", "sum"), cp=("custo_produto", "sum"),
                                      cc=("custo_canal", "sum"), m=("margem_contribuicao", "sum"))
    comp = comp.div(comp["r"], axis=0).mul(100).drop(columns="r").reset_index()
    comp = comp.melt(id_vars="canal", var_name="parte", value_name="pct")
    comp["parte"] = comp["parte"].map({"cp": "Custo do produto", "cc": "Taxa/comissão do canal", "m": "Margem de contribuição"})
    fig = px.bar(comp, y="canal", x="pct", color="parte", orientation="h", text=comp["pct"].map(lambda v: f"{num(v, 1)}%"),
                 color_discrete_map={"Custo do produto": "#CBD5E1", "Taxa/comissão do canal": AMBAR,
                                     "Margem de contribuição": VERDE})
    fig.update_traces(hovertemplate="%{y} · %{x:.1f}%<extra></extra>", textfont_size=12)
    fig.update_layout(xaxis=dict(ticksuffix="%", range=[0, 100], title=None), yaxis_title=None)
    st.plotly_chart(layout(fig, 230), width="stretch", config={"displayModeBar": False})

# ============================================================================
# ABA 3 — CLIENTES E REGIÕES
# ============================================================================
with aba3:
    ped_pagos = pagos.drop_duplicates("id_pedido")
    clientes_ativos = ped_pagos["id_cliente"].nunique()
    novos = ped_pagos.loc[ped_pagos["cliente_novo"], "id_cliente"].nunique()
    recorr_pct = 100 * (~ped_pagos["cliente_novo"]).sum() / len(ped_pagos)
    freq_media = len(ped_pagos) / clientes_ativos
    c = st.columns(4)
    for col, rot, val, sub in (
        (c[0], "Clientes que compraram", num(clientes_ativos), "no período selecionado"),
        (c[1], "Clientes novos", num(novos), "1ª compra paga no período"),
        (c[2], "Pedidos de recorrentes", f"{num(recorr_pct, 1)}%", "dos pedidos pagos"),
        (c[3], "Pedidos por cliente", num(freq_media, 2), "média no período"),
    ):
        col.markdown(f'<div class="kpi"><div class="rot">{rot}</div><div class="val">{val}</div>'
                     f'<div class="d">{sub}</div></div>', unsafe_allow_html=True)
    st.write("")

    col_a, col_b = st.columns([1.3, 1])
    with col_a:
        st.markdown("### Faturamento por UF")
        uf = pagos.groupby(["uf", "regiao"]).agg(fat=("receita", "sum"), ped=("id_pedido", "nunique")).reset_index()
        uf["ticket"] = uf["fat"] / uf["ped"]
        uf = uf.sort_values("fat", ascending=False)
        fig = px.bar(uf, x="uf", y="fat", color="regiao", color_discrete_map=CORES_REGIAO,
                     custom_data=["ped", "ticket"])
        fig.update_traces(hovertemplate="%{x}<br>R$ %{y:,.0f}<br>%{customdata[0]} pedidos · ticket R$ %{customdata[1]:,.2f}<extra></extra>")
        fig.update_layout(xaxis=dict(categoryorder="total descending", title=None), yaxis_title=None)
        fig.update_yaxes(tickprefix="R$ ", tickformat=",.0f")
        st.plotly_chart(layout(fig, 340), width="stretch", config={"displayModeBar": False})

    with col_b:
        st.markdown("### Participação por região")
        rg = pagos.groupby("regiao")["receita"].sum().reset_index()
        fig = px.pie(rg, names="regiao", values="receita", hole=0.55, color="regiao",
                     color_discrete_map=CORES_REGIAO)
        fig.update_traces(textinfo="label+percent", textposition="outside",
                          hovertemplate="%{label}<br>R$ %{value:,.0f} (%{percent})<extra></extra>")
        st.plotly_chart(layout(fig, 340, legenda=False), width="stretch", config={"displayModeBar": False})

    col_c, col_d = st.columns([1.3, 1])
    with col_c:
        st.markdown("### Pedidos pagos: clientes novos x recorrentes")
        nr = base[base["status"] == "pago"].drop_duplicates("id_pedido")
        nr = nr.assign(tipo=nr["cliente_novo"].map({True: "Novos", False: "Recorrentes"}))
        nr = nr.groupby(["mes", "tipo"])["id_pedido"].count().reset_index(name="pedidos")
        nr["rot"] = nr["mes"].map(rotulo_mes)
        fig = px.bar(nr, x="rot", y="pedidos", color="tipo",
                     color_discrete_map={"Novos": AZUL_CLARO, "Recorrentes": AZUL})
        fig.update_traces(hovertemplate="%{x}<br>%{y} pedidos<extra></extra>")
        fig.update_xaxes(categoryorder="array", categoryarray=[rotulo_mes(m) for m in MESES], title=None)
        fig.update_yaxes(title=None)
        st.plotly_chart(layout(fig, 320), width="stretch", config={"displayModeBar": False})

    with col_d:
        st.markdown("### Frequência de compra (histórico até o fim do período)")
        hist = base[(base["status"] == "pago") & (base["mes"] <= periodo[1])].drop_duplicates("id_pedido")
        fq = hist.groupby("id_cliente")["id_pedido"].count().clip(upper=5)
        fq = fq.value_counts().sort_index().reset_index()
        fq.columns = ["n", "clientes"]
        fq["faixa"] = fq["n"].map(lambda n: "5+ pedidos" if n >= 5 else f"{n} pedido{'s' if n > 1 else ''}")
        fq["pct"] = 100 * fq["clientes"] / fq["clientes"].sum()
        fig = px.bar(fq, x="faixa", y="clientes", text=fq["pct"].map(lambda v: f"{num(v, 1)}%"))
        fig.update_traces(marker_color=AZUL, hovertemplate="%{x}<br>%{y} clientes<extra></extra>")
        fig.update_layout(xaxis_title=None, yaxis_title="clientes", yaxis_tickformat=",d")
        st.plotly_chart(layout(fig, 320, legenda=False), width="stretch", config={"displayModeBar": False})

st.markdown(
    '<div class="rodape">Loja Aurora é uma empresa fictícia. <b>Todos os dados são fictícios</b>, '
    'gerados em Python (seed fixa) para demonstração. · Demo de portfólio Fluxa Code · '
    'Python · SQL (SQLite) · Streamlit · Plotly</div>',
    unsafe_allow_html=True,
)
