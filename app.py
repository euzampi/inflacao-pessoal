# App: sua inflação pessoal x IPCA oficial (dados do Banco Central)
# Uso local: python -m streamlit run app.py
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Sua inflação pessoal", page_icon="📈", layout="wide")

# Peso aproximado de cada grupo no IPCA (% do orçamento de uma família típica)
PESOS_IPCA = {  # usado só para a lista de grupos
    "Alimentação e bebidas": 22, "Transportes": 20, "Habitação": 15,
    "Saúde e cuidados pessoais": 14, "Despesas pessoais": 10, "Educação": 6,
    "Vestuário": 5, "Comunicação": 4, "Artigos de residência": 4,
}


@st.cache_data
def carrega():
    df = pd.read_csv("dados/series.csv", parse_dates=["data"])
    largo = df.pivot(index="data", columns="serie", values="valor").sort_index()
    return largo.loc[:largo["IPCA"].last_valid_index()]  # corta meses sem IPCA ainda


def pct(x, sinal=False):  # 5.53 -> "5,5%" (padrão brasileiro)
    return (f"{x:+.1f}" if sinal else f"{x:.1f}").replace(".", ",")


largo = carrega()
grupos = list(PESOS_IPCA)
fim = largo.index.max()

st.title("📈 Qual é a SUA inflação?")
st.caption(f"O IPCA mede a inflação de uma família média. Diga como você gasta e veja a sua. "
           f"Dados: Banco Central (SGS), até {fim:%m/%Y}.")

# ---------- barra lateral: quanto você gasta por mês (em R$, com nomes do dia a dia)
# Cada item do dia a dia corresponde a um grupo do IPCA
ITENS = {
    "🛒 Mercado, padaria e restaurantes": "Alimentação e bebidas",
    "🏠 Aluguel, condomínio, luz e água": "Habitação",
    "🚗 Combustível, app de transporte, ônibus": "Transportes",
    "💊 Plano de saúde, farmácia, academia": "Saúde e cuidados pessoais",
    "🎉 Lazer, viagens, salão, pets": "Despesas pessoais",
    "🎓 Faculdade, escola, cursos": "Educação",
    "👕 Roupas e calçados": "Vestuário",
    "📱 Celular, internet, streaming": "Comunicação",
    "🛋️ Móveis e eletrodomésticos": "Artigos de residência",
}
PERFIS = {  # gasto mensal típico em R$, na ordem de ITENS
    "Família média (pesos do IPCA)": [1100, 750, 1000, 700, 500, 300, 250, 200, 200],
    "Estudante que mora com os pais": [400, 0, 350, 100, 300, 900, 150, 120, 0],
    "Mora sozinho e trabalha": [1200, 2000, 600, 400, 500, 0, 200, 150, 100],
    "Família com filhos na escola": [2000, 2200, 1200, 1100, 600, 2500, 400, 250, 300],
    "Aposentado": [1300, 900, 300, 1500, 400, 0, 100, 150, 150],
}
st.sidebar.header("Quanto você gasta por mês?")
perfil = st.sidebar.selectbox("Comece por um perfil e ajuste:", list(PERFIS))
st.sidebar.caption("Valores aproximados já bastam. O que importa é a proporção entre eles.")
gastos = {}
for (item, grupo), padrao in zip(ITENS.items(), PERFIS[perfil]):
    gastos[grupo] = st.sidebar.number_input(item, 0, 100_000, padrao, step=50, key=f"{perfil}-{grupo}")
total = sum(gastos.values()) or 1
pesos = {g: v / total for g, v in gastos.items()}
st.sidebar.markdown(f"**Total: R$ {total:,.0f}/mês**".replace(",", "."))

periodos = {"Últimos 12 meses": 12, "Últimos 3 anos": 36, "Últimos 5 anos": 60, "Desde 2020": None}
periodo = st.sidebar.radio("Período", list(periodos), index=0)
n = periodos[periodo]
dados = largo.loc["2020":] if n is None else largo.tail(n)

# ---------- cálculo: inflação pessoal = média ponderada dos grupos, mês a mês, acumulada
mensal_pessoal = sum(dados[g] * w for g, w in pesos.items())
acum = pd.DataFrame({
    "Sua inflação": ((1 + mensal_pessoal / 100).cumprod() - 1) * 100,
    "IPCA oficial": ((1 + dados["IPCA"] / 100).cumprod() - 1) * 100,
    "Selic (rendimento)": ((1 + dados["Selic"] / 100).cumprod() - 1) * 100,
})
sua, ipca, selic = acum.iloc[-1]

c1, c2, c3 = st.columns(3)
c1.metric("Sua inflação", f"{pct(sua)}%", f"{pct(sua - ipca, True)} p.p. vs IPCA", delta_color="inverse")
c2.metric("IPCA oficial", f"{pct(ipca)}%")
c3.metric("Selic no período", f"{pct(selic)}%", f"{pct(selic - sua, True)} p.p. vs sua inflação")

if sua > ipca:
    st.warning(f"No período, a sua inflação ficou **{pct(sua - ipca)} pontos acima** do IPCA. "
               "Seu custo de vida subiu mais que o da família média.")
else:
    st.success(f"No período, a sua inflação ficou **{pct(ipca - sua)} pontos abaixo** do IPCA.")

# ---------- gráficos
col_a, col_b = st.columns([3, 2])
with col_a:
    fig = px.line(acum, labels={"value": "% acumulado", "data": "", "variable": ""},
                  color_discrete_map={"Sua inflação": "#E4572E", "IPCA oficial": "#0B1F3A",
                                      "Selic (rendimento)": "#2E9E5B"})
    fig.update_layout(title="Acumulado no período", legend=dict(orientation="h", y=1.1), height=420)
    st.plotly_chart(fig, width="stretch")
with col_b:
    contrib = pd.DataFrame({
        "grupo": grupos,
        "subiu": [((1 + dados[g] / 100).prod() - 1) * 100 for g in grupos],
        "peso": [pesos[g] * 100 for g in grupos],
    }).sort_values("subiu")
    fig2 = px.bar(contrib, x="subiu", y="grupo", orientation="h", text_auto=".1f",
                  color="peso", color_continuous_scale="Oranges",
                  labels={"subiu": "% que o grupo subiu", "grupo": "", "peso": "seu peso (%)"})
    fig2.update_layout(title="Quanto cada grupo subiu", height=420)
    st.plotly_chart(fig2, width="stretch")

# ---------- quanto seu dinheiro perdeu
st.subheader("💸 E o seu dinheiro?")
valor = st.number_input("Quanto você tinha guardado no início do período? (R$)", 0, 10_000_000, 1000, step=100)
parado = valor / (1 + sua / 100)
rendendo = valor * (1 + selic / 100) / (1 + sua / 100)
d1, d2 = st.columns(2)
d1.metric("Parado na conta, hoje compra o mesmo que", f"R$ {parado:,.0f}".replace(",", "."))
d2.metric("Rendendo a Selic, hoje compra o mesmo que", f"R$ {rendendo:,.0f}".replace(",", "."))

st.divider()
st.caption("Feito com Python (requests + pandas), Streamlit e Plotly · dados do Sistema Gerenciador de Séries "
           "Temporais (SGS) do Banco Central · código no GitHub.")
