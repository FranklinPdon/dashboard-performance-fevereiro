import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Painel Fevereiro", layout="wide")

# =============================
# METAS
# =============================

META_VALOR = 3193147.61
META_KG = 164430

# =============================
# CARREGAR DADOS
# =============================

@st.cache_data
def carregar_dados():
    df = pd.read_excel("base.xlsx")
    df.columns = df.columns.str.strip()
    df = df[df["Vendedor 1"] != "KP"]
    return df

df = carregar_dados()

# =============================
# FILTROS
# =============================

st.sidebar.header("Filtros")

estado = st.sidebar.multiselect(
    "Estado",
    df["Estado"].dropna().unique(),
    default=df["Estado"].dropna().unique()
)

vendedor = st.sidebar.multiselect(
    "Vendedor",
    df["Vendedor 1"].dropna().unique(),
    default=df["Vendedor 1"].dropna().unique()
)

grupo = st.sidebar.multiselect(
    "Grupo",
    df["Nome Grupo"].dropna().unique(),
    default=df["Nome Grupo"].dropna().unique()
)

df_filtrado = df[
    (df["Estado"].isin(estado)) &
    (df["Vendedor 1"].isin(vendedor)) &
    (df["Nome Grupo"].isin(grupo))
]

# =============================
# CÁLCULOS
# =============================

faturamento = df_filtrado["Total"].sum()
quantidade = df_filtrado["Quantidade"].sum()

percentual_meta = (faturamento / META_VALOR) * 100 if META_VALOR != 0 else 0
falta_meta = META_VALOR - faturamento

percentual_meta_kg = (quantidade / META_KG) * 100 if META_KG != 0 else 0
falta_meta_kg = META_KG - quantidade

# =============================
# CABEÇALHO
# =============================

st.image("CAPA.png", width=1000, caption="")
st.title("Painel de Performance Comercial – Fevereiro")

# =============================
# KPIs FINANCEIROS
# =============================

col1, col2, col3, col4 = st.columns(4)

col1.metric(" Meta de Faturamento", f"R$ {META_VALOR:,.2f}")
col2.metric(" Faturamento Realizado", f"R$ {faturamento:,.2f}")
col3.metric(" Atingimento da Meta (%)", f"{percentual_meta:,.2f}%")
col4.metric(" Saldo para Meta", f"R$ {falta_meta:,.2f}")

st.divider()

# =============================
# KPIs VOLUME
# =============================

col5, col6, col7 = st.columns(3)

col5.metric(" Meta de Volume (KG)", f"{META_KG:,.0f} KG")
col6.metric(" Volume Comercializado (KG)", f"{quantidade:,.0f} KG")
col7.metric(" Atingimento da Meta de Volume (%)", f"{percentual_meta_kg:,.2f}%")

st.divider()

# =============================
# TOP 3 PRODUTOS
# =============================

top_produtos = (
    df_filtrado.groupby("Descricao")["Total"]
    .sum()
    .sort_values(ascending=False)
    .head(3)
    .reset_index()
)

st.subheader(" Top 3 Produtos com Maior Performance de Vendas")

fig_prod = px.bar(top_produtos, x="Descricao", y="Total", text_auto=True)
st.plotly_chart(fig_prod, use_container_width=True)

# =============================
# PRODUTOS MENOS VENDIDOS
# =============================

bottom_produtos = (
    df_filtrado.groupby("Descricao")["Total"]
    .sum()
    .sort_values(ascending=True)
    .head(3)
    .reset_index()
)

st.subheader(" Produtos com Menor Performance de Vendas")

fig_bottom = px.bar(bottom_produtos, x="Descricao", y="Total", text_auto=True)
st.plotly_chart(fig_bottom, use_container_width=True)

# =============================
# RANKING VENDEDORES
# =============================

ranking = (
    df_filtrado.groupby("Vendedor 1")["Total"]
    .sum()
    .sort_values(ascending=False)
    .reset_index()
)

st.subheader(" Ranking de Performance dos Vendedores")

fig_vend = px.bar(ranking, x="Vendedor 1", y="Total", text_auto=True)
st.plotly_chart(fig_vend, use_container_width=True)

st.subheader("Top 3 Vendedores – Fevereiro")
st.dataframe(ranking.head(3), use_container_width=True)

# =============================
# TOP 3 CLIENTES
# =============================

top_clientes = (
    df_filtrado.groupby("Nome")["Total"]
    .sum()
    .sort_values(ascending=False)
    .head(3)
    .reset_index()
)

st.subheader(" Top 3 Principais Clientes por Faturamento – Fevereiro")

fig_clientes = px.bar(top_clientes, x="Nome", y="Total", text_auto=True)
st.plotly_chart(fig_clientes, use_container_width=True)

# =============================
# PARTICIPAÇÃO % DOS CLIENTES
# =============================

top_clientes["% Participação"] = (
    top_clientes["Total"] / faturamento * 100
)

st.subheader(" Participação dos Principais Clientes no Faturamento (%)")

st.dataframe(
    top_clientes.style.format({
        "Total": "R$ {:,.2f}",
        "% Participação": "{:.2f}%"
    }),
    use_container_width=True
)

# =============================
# TOP 3 ESTADOS
# =============================

top_estados = (
    df_filtrado.groupby("Estado")["Total"]
    .sum()
    .sort_values(ascending=False)
    .head(3)
    .reset_index()
)

st.subheader(" Estados com Maior Representatividade em Receita – Fevereiro")

fig_estados = px.bar(top_estados, x="Estado", y="Total", text_auto=True)
st.plotly_chart(fig_estados, use_container_width=True)

# =============================
# ESTADOS QUE MENOS COMPRARAM
# =============================

bottom_estados = (
    df_filtrado.groupby("Estado")["Total"]
    .sum()
    .sort_values(ascending=True)
    .head(3)
    .reset_index()
)

st.subheader(" Estados com Menor Representatividade em Receita – Fevereiro")

fig_bottom_estados = px.bar(bottom_estados, x="Estado", y="Total", text_auto=True)
st.plotly_chart(fig_bottom_estados, use_container_width=True)

st.divider()

# =============================
# BASE DETALHADA
# =============================

st.subheader(" Base de Dados Detalhada")
st.dataframe(df_filtrado, use_container_width=True)
