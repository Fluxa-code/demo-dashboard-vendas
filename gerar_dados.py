"""
Gera os dados FICTÍCIOS da "Loja Aurora" (e-commerce de casa e decoração).

Todos os dados são inventados para demonstração. Nenhum nome, cliente ou número
corresponde a uma empresa real. A seed é fixa: rodar de novo gera exatamente os
mesmos arquivos.

Uso:
    python gerar_dados.py            # gera os CSVs em ./dados

Saída (./dados):
    produtos.csv, canais.csv, vendedores.csv, clientes.csv,
    pedidos.csv, itens_pedido.csv, metas_mensais.csv

Problemas "plantados" para o dashboard revelar:
    1. Eletroportáteis: fornecedor reajustou o custo em ~15% a partir de mar/2026
       e o preço de venda não foi repassado -> margem da categoria cai.
    2. Marketplace: em ago/2026 a taxa de cancelamento dispara (atraso de
       transportadora) -> canal fica bem abaixo da meta naquele mês.
    3. Um consultor concede descontos bem maiores que o resto do time no
       WhatsApp -> vende bem, mas com margem menor.
"""

from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
INICIO = date(2025, 6, 1)
FIM = date(2026, 11, 30)  # 18 meses completos (dez/2026 ainda em andamento)
BLACK_FRIDAYS = [date(2025, 11, 28), date(2026, 11, 27)]
PASTA = Path(__file__).parent / "dados"

rng = np.random.default_rng(SEED)

# --------------------------------------------------------------------------
# Dimensões
# --------------------------------------------------------------------------
# (nome, categoria, preço de venda, % de custo sobre o preço, peso de popularidade)
PRODUTOS = [
    ("Jogo de Panelas Antiaderente 5 pçs", "Cozinha", 389.90, 0.52, 5),
    ("Conjunto de Facas Inox 6 pçs", "Cozinha", 149.90, 0.45, 6),
    ("Tábua de Corte Bambu Grande", "Cozinha", 69.90, 0.38, 8),
    ("Jogo de Pratos Cerâmica 12 pçs", "Cozinha", 249.90, 0.48, 5),
    ("Kit Potes Herméticos Vidro 10 pçs", "Cozinha", 129.90, 0.44, 9),
    ("Garrafa Térmica 1L Inox", "Cozinha", 89.90, 0.41, 8),
    ("Jogo de Taças Cristal 6 pçs", "Cozinha", 159.90, 0.47, 4),
    ("Jogo de Lençol Queen 200 fios", "Cama e Banho", 219.90, 0.46, 7),
    ("Edredom Casal Dupla Face", "Cama e Banho", 279.90, 0.50, 5),
    ("Kit Toalhas de Banho 4 pçs", "Cama e Banho", 139.90, 0.42, 8),
    ("Travesseiro Viscoelástico", "Cama e Banho", 119.90, 0.40, 7),
    ("Manta Sofá Tricô", "Cama e Banho", 99.90, 0.39, 6),
    ("Roupão Adulto Algodão", "Cama e Banho", 159.90, 0.45, 3),
    ("Vaso Cerâmica Artesanal", "Decoração", 89.90, 0.33, 7),
    ("Quadro Decorativo 60x40", "Decoração", 129.90, 0.30, 6),
    ("Espelho Redondo Moldura Dourada", "Decoração", 299.90, 0.42, 4),
    ("Kit Almofadas Decorativas 4 un.", "Decoração", 149.90, 0.36, 6),
    ("Vela Aromática Pote Vidro", "Decoração", 49.90, 0.28, 10),
    ("Tapete Sala 2x1,5 m", "Decoração", 349.90, 0.49, 3),
    ("Organizador Gavetas 6 divisórias", "Organização", 59.90, 0.37, 8),
    ("Cesto Roupa Fibra Natural", "Organização", 119.90, 0.40, 5),
    ("Kit Caixas Organizadoras 3 un.", "Organização", 89.90, 0.38, 7),
    ("Sapateira Vertical 10 pares", "Organização", 139.90, 0.45, 4),
    ("Cabideiro de Chão Madeira", "Organização", 199.90, 0.47, 3),
    ("Luminária de Mesa Articulada", "Iluminação", 159.90, 0.44, 5),
    ("Pendente Industrial Preto", "Iluminação", 189.90, 0.46, 4),
    ("Fita LED 5 m RGB Wi-Fi", "Iluminação", 99.90, 0.40, 7),
    ("Abajur Cúpula Linho", "Iluminação", 139.90, 0.43, 4),
    ("Cordão de Luz Varal 10 m", "Iluminação", 59.90, 0.35, 6),
    ("Air Fryer 4L Digital", "Eletroportáteis", 449.90, 0.66, 6),
    ("Liquidificador 1200W", "Eletroportáteis", 229.90, 0.63, 5),
    ("Cafeteira Elétrica 30 xícaras", "Eletroportáteis", 159.90, 0.61, 5),
    ("Mixer 3 em 1", "Eletroportáteis", 199.90, 0.62, 4),
    ("Chaleira Elétrica Inox 1,8L", "Eletroportáteis", 129.90, 0.60, 5),
    ("Sanduicheira Grill", "Eletroportáteis", 119.90, 0.61, 4),
    ("Aspirador Vertical 2 em 1", "Eletroportáteis", 399.90, 0.65, 3),
]

# canal, taxa do canal sobre a receita (comissão marketplace / gateway / maquininha)
CANAIS = [
    ("Site", 0.045, "Gateway de pagamento + antifraude"),
    ("Marketplace", 0.165, "Comissão média do marketplace"),
    ("WhatsApp", 0.020, "Link de pagamento / Pix"),
]

VENDEDORES = [
    # id, nome fictício, equipe, peso por canal (Site, Marketplace, WhatsApp), desconto extra médio
    (1, "Ana Paula R.", "Inside sales", (0.05, 0.05, 0.30), 0.00),
    (2, "Bruno C.", "Inside sales", (0.05, 0.05, 0.27), 0.09),  # descontão
    (3, "Carla M.", "Inside sales", (0.05, 0.05, 0.23), 0.01),
    (4, "Diego S.", "E-commerce", (0.30, 0.28, 0.08), 0.00),
    (5, "Fernanda L.", "E-commerce", (0.28, 0.30, 0.07), 0.00),
    (6, "Gustavo T.", "E-commerce", (0.27, 0.27, 0.05), 0.00),
]

# UF -> (região, peso, cidades)
UFS = {
    "SP": ("Sudeste", 0.33, ["São Paulo", "Campinas", "Santos", "Ribeirão Preto", "Sorocaba", "São José dos Campos"]),
    "RJ": ("Sudeste", 0.11, ["Rio de Janeiro", "Niterói", "Petrópolis", "Volta Redonda"]),
    "MG": ("Sudeste", 0.11, ["Belo Horizonte", "Uberlândia", "Juiz de Fora", "Contagem"]),
    "ES": ("Sudeste", 0.02, ["Vitória", "Vila Velha"]),
    "PR": ("Sul", 0.07, ["Curitiba", "Londrina", "Maringá"]),
    "RS": ("Sul", 0.07, ["Porto Alegre", "Caxias do Sul", "Pelotas"]),
    "SC": ("Sul", 0.06, ["Florianópolis", "Joinville", "Blumenau"]),
    "BA": ("Nordeste", 0.045, ["Salvador", "Feira de Santana"]),
    "PE": ("Nordeste", 0.03, ["Recife", "Olinda"]),
    "CE": ("Nordeste", 0.028, ["Fortaleza", "Juazeiro do Norte"]),
    "RN": ("Nordeste", 0.009, ["Natal"]),
    "PB": ("Nordeste", 0.008, ["João Pessoa"]),
    "MA": ("Nordeste", 0.007, ["São Luís"]),
    "AL": ("Nordeste", 0.006, ["Maceió"]),
    "SE": ("Nordeste", 0.005, ["Aracaju"]),
    "PI": ("Nordeste", 0.005, ["Teresina"]),
    "GO": ("Centro-Oeste", 0.03, ["Goiânia", "Anápolis"]),
    "DF": ("Centro-Oeste", 0.03, ["Brasília"]),
    "MT": ("Centro-Oeste", 0.014, ["Cuiabá"]),
    "MS": ("Centro-Oeste", 0.012, ["Campo Grande"]),
    "PA": ("Norte", 0.012, ["Belém"]),
    "AM": ("Norte", 0.009, ["Manaus"]),
    "TO": ("Norte", 0.003, ["Palmas"]),
    "RO": ("Norte", 0.003, ["Porto Velho"]),
    "AC": ("Norte", 0.001, ["Rio Branco"]),
    "AP": ("Norte", 0.001, ["Macapá"]),
    "RR": ("Norte", 0.001, ["Boa Vista"]),
}

# sazonalidade mensal (1 = mês "normal")
SAZONALIDADE_MES = {1: 0.80, 2: 0.78, 3: 0.92, 4: 0.95, 5: 1.12, 6: 1.02,
                    7: 0.90, 8: 1.00, 9: 0.94, 10: 1.00, 11: 1.18, 12: 1.30}
# efeito do dia da semana (seg=0 ... dom=6)
SAZONALIDADE_DIA = [1.12, 1.08, 1.04, 1.00, 0.95, 0.86, 0.90]

# peso extra por categoria em certos meses
SAZONALIDADE_CATEGORIA = {
    "Cama e Banho": {6: 1.4, 7: 1.5, 8: 1.3},       # inverno
    "Decoração": {11: 1.3, 12: 1.6},                # festas
    "Iluminação": {11: 1.2, 12: 1.7},               # luzes de Natal
    "Eletroportáteis": {5: 1.4, 11: 1.6, 12: 1.4},  # Dia das Mães, BF, Natal
    "Cozinha": {5: 1.3, 12: 1.2},
}


def fator_dia(d: date) -> float:
    """Multiplicador de volume do dia: tendência + mês + dia da semana + datas comerciais."""
    meses_desde_inicio = (d.year - INICIO.year) * 12 + d.month - INICIO.month
    tendencia = 1.0 + 0.018 * meses_desde_inicio  # crescimento ~2%/mês
    f = tendencia * SAZONALIDADE_MES[d.month] * SAZONALIDADE_DIA[d.weekday()]

    for bf in BLACK_FRIDAYS:
        delta = (d - bf).days
        if delta == 0:
            f *= 4.2
        elif delta in (-1, 1, 2):
            f *= 2.2
        elif delta == 3:  # Cyber Monday
            f *= 2.0
        elif -7 <= delta <= -2:
            f *= 1.3

    # Natal: pico até 20/12, queda depois
    if d.month == 12:
        if 1 <= d.day <= 20:
            f *= 1.25
        elif d.day >= 24:
            f *= 0.55
    # Dia das Mães (2º domingo de maio) e Dia dos Namorados (12/06)
    if d.month == 5 and 1 <= d.day <= 12:
        f *= 1.3
    if d.month == 6 and 5 <= d.day <= 12:
        f *= 1.25
    # Dia dos Pais (2º domingo de agosto)
    if d.month == 8 and 1 <= d.day <= 10:
        f *= 1.15
    return f


def em_black_week(d: date) -> bool:
    return any(-3 <= (d - bf).days <= 3 for bf in BLACK_FRIDAYS)


def main() -> None:
    PASTA.mkdir(exist_ok=True)

    # ---------------- produtos ----------------
    produtos = pd.DataFrame(PRODUTOS, columns=["produto", "categoria", "preco_lista", "pct_custo", "peso"])
    produtos.insert(0, "id_produto", [f"P{i:03d}" for i in range(1, len(produtos) + 1)])
    produtos["sku"] = [f"AUR-{c[:3].upper()}-{i:03d}" for i, c in enumerate(produtos["categoria"], 1)]
    produtos["custo_unitario"] = (produtos["preco_lista"] * produtos["pct_custo"]).round(2)

    canais = pd.DataFrame(CANAIS, columns=["canal", "taxa_canal", "descricao_taxa"])
    vendedores = pd.DataFrame(
        [(v[0], v[1], v[2]) for v in VENDEDORES], columns=["id_vendedor", "vendedor", "equipe"]
    )

    uf_lista = list(UFS)
    uf_pesos = np.array([UFS[u][1] for u in uf_lista])
    uf_pesos = uf_pesos / uf_pesos.sum()

    canal_nomes = [c[0] for c in CANAIS]
    pesos_vend = np.array([v[3] for v in VENDEDORES])  # (6, 3)
    desc_extra_vend = np.array([v[4] for v in VENDEDORES])

    pop = produtos["peso"].to_numpy(dtype=float)
    cats = produtos["categoria"].to_numpy()
    precos = produtos["preco_lista"].to_numpy()
    custos_base = produtos["custo_unitario"].to_numpy()
    eh_eletro = cats == "Eletroportáteis"

    clientes: list[dict] = []
    pedidos: list[dict] = []
    itens: list[dict] = []
    receita_bruta_meta: dict[tuple[str, str], float] = {}

    base_pedidos_dia = 14.0
    n_ped = 0
    d = INICIO
    while d <= FIM:
        lam = base_pedidos_dia * fator_dia(d)
        n = rng.poisson(lam)
        black = em_black_week(d)
        mes = d.strftime("%Y-%m")

        # pesos de produto ajustados pela sazonalidade da categoria
        pesos_prod = pop.copy()
        for cat, meses in SAZONALIDADE_CATEGORIA.items():
            if d.month in meses:
                pesos_prod[cats == cat] *= meses[d.month]
        pesos_prod = pesos_prod / pesos_prod.sum()

        # problema plantado 1: custo dos eletroportáteis +15% a partir de mar/2026
        custos = custos_base.copy()
        if d >= date(2026, 3, 1):
            custos[eh_eletro] = custos[eh_eletro] * 1.15
        elif d >= date(2026, 2, 1):
            custos[eh_eletro] = custos[eh_eletro] * 1.06

        for _ in range(n):
            n_ped += 1
            id_pedido = f"AUR-{d.year}-{n_ped:06d}"

            # canal (na Black Week o marketplace ganha participação)
            p_canal = np.array([0.30, 0.55, 0.15]) if black else np.array([0.44, 0.40, 0.16])
            canal_idx = rng.choice(3, p=p_canal)
            canal = canal_nomes[canal_idx]

            # cliente novo x recorrente (recorrência cresce com a base)
            p_novo = max(0.52, 0.85 - 0.0004 * len(clientes))
            if not clientes or rng.random() < p_novo:
                uf = rng.choice(uf_lista, p=uf_pesos)
                cidades = UFS[uf][2]
                pc = np.array([0.55] + [0.45 / (len(cidades) - 1)] * (len(cidades) - 1)) if len(cidades) > 1 else np.array([1.0])
                cidade = rng.choice(cidades, p=pc)
                id_cliente = f"C{len(clientes) + 1:05d}"
                clientes.append({"id_cliente": id_cliente, "cidade": cidade, "uf": uf,
                                 "regiao": UFS[uf][0], "data_cadastro": d.isoformat(),
                                 "_fidelidade": rng.gamma(1.2, 1.0)})
            else:
                # clientes mais "fiéis" voltam mais
                fid = np.array([c["_fidelidade"] for c in clientes])
                idx = rng.choice(len(clientes), p=fid / fid.sum())
                id_cliente = clientes[idx]["id_cliente"]

            pv = pesos_vend[:, canal_idx] / pesos_vend[:, canal_idx].sum()
            v_idx = rng.choice(len(VENDEDORES), p=pv)
            id_vendedor = int(VENDEDORES[v_idx][0])

            # status (problema plantado 2: marketplace em ago/2026)
            p_cancel = {"Site": 0.040, "Marketplace": 0.060, "WhatsApp": 0.030}[canal]
            if canal == "Marketplace" and mes == "2026-08":
                p_cancel = 0.21
            elif canal == "Marketplace" and mes == "2026-09":
                p_cancel = 0.10
            p_dev = {"Site": 0.020, "Marketplace": 0.030, "WhatsApp": 0.012}[canal]
            r = rng.random()
            status = "cancelado" if r < p_cancel else ("devolvido" if r < p_cancel + p_dev else "pago")

            # itens
            n_itens = rng.choice([1, 2, 3, 4], p=[0.58, 0.28, 0.10, 0.04])
            if canal == "WhatsApp":
                n_itens = min(4, n_itens + rng.choice([0, 1], p=[0.6, 0.4]))
            prods = rng.choice(len(produtos), size=n_itens, replace=False, p=pesos_prod)

            for pi in prods:
                qtd = int(rng.choice([1, 2, 3], p=[0.82, 0.14, 0.04]))
                preco = precos[pi]
                if black:
                    desc = rng.choice([0.15, 0.20, 0.25, 0.30], p=[0.30, 0.35, 0.25, 0.10])
                elif canal == "Site":
                    desc = rng.choice([0.0, 0.05, 0.10], p=[0.65, 0.25, 0.10])
                elif canal == "Marketplace":
                    desc = rng.choice([0.0, 0.05, 0.08], p=[0.70, 0.20, 0.10])
                else:
                    desc = rng.choice([0.0, 0.05, 0.10], p=[0.55, 0.30, 0.15])
                    # problema plantado 3: consultor que dá desconto extra
                    desc += desc_extra_vend[v_idx] * rng.uniform(0.6, 1.4)
                desc = float(round(min(desc, 0.35), 4))

                bruto = round(preco * qtd, 2)
                v_desc = round(bruto * desc, 2)
                liquido = round(bruto - v_desc, 2)
                custo = round(custos[pi] * qtd, 2)
                itens.append({
                    "id_pedido": id_pedido,
                    "id_produto": produtos.at[pi, "id_produto"],
                    "quantidade": qtd,
                    "preco_unitario": preco,
                    "desconto_pct": desc,
                    "valor_bruto": bruto,
                    "valor_desconto": v_desc,
                    "valor_liquido": liquido,
                    "custo_total": custo,
                })
                chave = (mes, canal)
                receita_bruta_meta[chave] = receita_bruta_meta.get(chave, 0.0) + liquido

            hora = int(rng.choice(range(24), p=_dist_horas()))
            pedidos.append({
                "id_pedido": id_pedido,
                "data_pedido": d.isoformat(),
                "hora": hora,
                "id_cliente": id_cliente,
                "canal": canal,
                "id_vendedor": id_vendedor,
                "status": status,
            })
        d += timedelta(days=1)

    # ---------------- metas mensais por canal ----------------
    # A meta é definida "no início do mês" a partir do potencial do canal
    # (receita de todos os pedidos, antes de cancelamentos/devoluções) com um
    # ruído de planejamento, arredondada para R$ 500.
    metas = []
    for (mes, canal), valor in sorted(receita_bruta_meta.items()):
        fator = rng.uniform(0.90, 1.02)
        if canal == "Marketplace" and mes == "2026-08":
            fator = 1.0
        metas.append({"mes": mes, "canal": canal,
                      "meta_faturamento": round(valor * fator / 500) * 500})
    metas_df = pd.DataFrame(metas)

    clientes_df = pd.DataFrame(clientes).drop(columns="_fidelidade")
    pedidos_df = pd.DataFrame(pedidos)
    itens_df = pd.DataFrame(itens)

    produtos_out = produtos[["id_produto", "sku", "produto", "categoria", "preco_lista", "custo_unitario"]]
    produtos_out.to_csv(PASTA / "produtos.csv", index=False)
    canais.to_csv(PASTA / "canais.csv", index=False)
    vendedores.to_csv(PASTA / "vendedores.csv", index=False)
    clientes_df.to_csv(PASTA / "clientes.csv", index=False)
    pedidos_df.to_csv(PASTA / "pedidos.csv", index=False)
    itens_df.to_csv(PASTA / "itens_pedido.csv", index=False)
    metas_df.to_csv(PASTA / "metas_mensais.csv", index=False)

    print(f"Período: {INICIO} a {FIM}")
    print(f"Pedidos: {len(pedidos_df):,} | Itens: {len(itens_df):,} | Clientes: {len(clientes_df):,}")
    print(f"Receita líquida (todos os status): R$ {itens_df['valor_liquido'].sum():,.2f}")
    print(f"Arquivos salvos em: {PASTA}")


_HORAS = None


def _dist_horas() -> np.ndarray:
    """Distribuição de pedidos ao longo do dia (pico no almoço e à noite)."""
    global _HORAS
    if _HORAS is None:
        w = np.array([0.4, 0.2, 0.1, 0.1, 0.1, 0.2, 0.5, 1.0, 1.8, 2.6, 3.2, 3.6,
                      4.2, 4.0, 3.5, 3.3, 3.2, 3.4, 3.9, 4.6, 5.2, 5.0, 3.6, 1.6])
        _HORAS = w / w.sum()
    return _HORAS


if __name__ == "__main__":
    main()
