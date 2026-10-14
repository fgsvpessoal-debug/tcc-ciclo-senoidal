import streamlit as st
import numpy as np
import plotly.graph_objects as go

# 1. Configuração Inicial da Página
st.set_page_config(page_title="Ciclo Senoidal Social", layout="wide")

st.title("Dashboard Analítico: Ciclo Senoidal Social (CSS)")
st.markdown("Ferramenta metodológica para análise empírica de regimes históricos e contemporâneos, mapeando a oscilação entre Utopia e Distopia. (dados referentes a 2020-2024)")

# Função da fórmula do ICSS
def calcular_icss(idh, liberdade, democracia, gini_bruto):
    termo_igualdade = 100 - gini_bruto
    return (idh + liberdade + democracia + termo_igualdade) / 4

# 2. Base de Dados Históricos
paises = {
    "Suíça (2020-2024)": {
        "cor": "green", 
        "x_pos": 0.8, 
        "idh": 96.7, 
        "liberdade": 96.0, 
        "democracia": 84.7, 
        "gini_bruto": 33.8
    },
    "Nova Zelândia (2020-2024)": {
        "cor": "green", 
        "x_pos": 1.2, 
        "idh": 93.9, 
        "liberdade": 99.0, 
        "democracia": 80.9, 
        "gini_bruto": 33.0
    },
    "Brasil (2020-2024)": {
        "cor": "#D4AC0D", 
        "x_pos": 0.4, 
        "idh": 76.0, 
        "liberdade": 73.0, 
        "democracia": 71.2, 
        "gini_bruto": 52.0
    },
    "Venezuela (2020-2024)": {
        "cor": "red", 
        "x_pos": 2.4, 
        "idh": 69.9, 
        "liberdade": 13.0, 
        "democracia": 4.9, 
        "gini_bruto": 51.0
    },
    "Coreia do Norte (2020-2024)": {
        "cor": "black", 
        "x_pos": 2.7, 
        "idh": 62.0, 
        "liberdade": 3.0, 
        "democracia": 10.8, 
        "gini_bruto": 50.0
    },
    "Alemanha Nazista (1933-1945)": {
        "cor": "black", 
        "x_pos": 2.9, 
        "idh": 45.0, 
        "liberdade": 0.0, 
        "democracia": 0.0, 
        "gini_bruto": 55.0
    },
    "Itália Fascista (1922-1943)": {
        "cor": "black", 
        "x_pos": 3.2, 
        "idh": 50.0, 
        "liberdade": 5.0, 
        "democracia": 0.0, 
        "gini_bruto": 55.0
    }
}

for nome, dados in paises.items():
    dados["icss"] = calcular_icss(
        dados["idh"],
        dados["liberdade"],
        dados["democracia"],
        dados["gini_bruto"]
    )

# 3. Barra Lateral (Inputs Interativos e Controles de Exibição)
st.sidebar.header("Simule sua Sociedade")
st.sidebar.markdown("Ajuste os parâmetros abaixo para calcular o ICSS e posicionar sua simulação no gráfico.")

idh = st.sidebar.slider("IDH (Sen) - Ajustado", 0.0, 100.0, 76.0, 0.1)
liberdade = st.sidebar.slider("Liberdade Civil (Orwell)", 0.0, 100.0, 73.0, 0.1)
democracia = st.sidebar.slider("Democracia (Acton) - Ajustada", 0.0, 100.0, 71.2, 0.1)
gini = st.sidebar.slider("Índice de Gini (Desigualdade bruta)", 0.0, 100.0, 52.0, 0.1)

icss_simulado = calcular_icss(idh, liberdade, democracia, gini)

st.sidebar.markdown("---")
st.sidebar.subheader(f"🏆 Seu ICSS Final: {icss_simulado:.2f}")

if icss_simulado >= 80:
    st.sidebar.success("Fase Utópica: Desenvolvimento como Liberdade consolidado.")
elif icss_simulado >= 50:
    st.sidebar.warning("Fase de Transição: Tensão institucional e risco de corrupção.")
else:
    st.sidebar.error("Fase Distópica: Concentração de poder e alienação.")

# --- Controles de Ativação / Desativação na Barra Lateral ---
st.sidebar.markdown("---")
st.sidebar.header("Filtros de Exibição")
st.sidebar.markdown("Ative ou desative os elementos no gráfico e na tabela:")

estados_visibilidade = {}
estados_visibilidade["Sua Simulação"] = st.sidebar.checkbox("Sua Simulação", value=True)

st.sidebar.markdown("---")
st.sidebar.markdown("**Países e Regimes:**")
for nome in paises.keys():
    estados_visibilidade[nome] = st.sidebar.checkbox(nome, value=True)

# 4. Construção do Gráfico Matemático com Plotly
x_onda = np.linspace(0, 4 * np.pi, 2000)
y_onda = 50 * np.sin(x_onda - np.pi/2) + 50

fig = go.Figure()

fig.add_trace(go.Scatter(
    x=x_onda, y=y_onda,
    mode='lines',
    line=dict(color='royalblue', width=3),
    hoverinfo='skip'
))

def obter_categoria(cor):
    if cor == "green": return "Eutopia"
    elif cor == "#D4AC0D": return "Transição Eutópica"
    elif cor == "red": return "Transição Distópica"
    else: return "Distopia"

# ============================================================================
# Agrupamento de pontos próximos para exibir múltiplas caixas de hover
# ============================================================================
RAIO_PROXIMIDADE = 0.07
X_RANGE = 4 * np.pi
Y_RANGE = 120

def distancia_normalizada(p1, p2):
    dx = (p1["x"] - p2["x"]) / X_RANGE
    dy = (p1["y"] - p2["y"]) / Y_RANGE
    return np.sqrt(dx ** 2 + dy ** 2)

def agrupar_pontos_proximos(pontos, raio):
    n = len(pontos)
    pai = list(range(n))

    def find(i):
        while pai[i] != i:
            pai[i] = pai[pai[i]]
            i = pai[i]
        return i

    def unir(i, j):
        ri, rj = find(i), find(j)
        if ri != rj:
            pai[ri] = rj

    for i in range(n):
        for j in range(i + 1, n):
            if distancia_normalizada(pontos[i], pontos[j]) <= raio:
                unir(i, j)

    grupos = {}
    for i in range(n):
        raiz = find(i)
        grupos.setdefault(raiz, []).append(i)
    return grupos

DIVISOR_HOVER = "<br><span style='color:#bbbbbb;'>────────────────</span><br>"

# --- 4.1 Coleta apenas dos pontos ativos ---
pontos_historicos = []
for nome, dados in paises.items():
    if not estados_visibilidade.get(nome, True):
        continue
    
    icss = dados["icss"]
    x_candidatos = x_onda[np.isclose(y_onda, icss, atol=0.5)]

    if len(x_candidatos) > 0:
        x_ponto = x_candidatos[np.argmin(np.abs(x_candidatos - (dados["x_pos"] * np.pi)))]
        categoria_texto = obter_categoria(dados["cor"])

        hover_individual = (
            f"<span style='color:#111111;'>"
            f"<b style='font-size:16px;'>{nome}</b><br><br>"
            f"IDH Estimado (Sen): <b>{dados['idh']}</b><br>"
            f"Liberdade (Orwell): <b>{dados['liberdade']}</b><br>"
            f"Democracia (Acton): <b>{dados['democracia']}</b><br>"
            f"Gini Bruto (Marx): <b>{dados['gini_bruto']}</b><br>"
            f"Igualdade Distributiva: <b>{(100 - dados['gini_bruto']):.1f}</b><br><br>"
            f"</span>"
            f"<span style='color:{dados['cor']}; font-size:15px;'>"
            f"<b>ICSS Final: {icss:.2f}</b><br>"
            f"<b>{categoria_texto.upper()}</b></span>"
        )

        pontos_historicos.append({
            "nome": nome,
            "x": x_ponto,
            "y": icss,
            "cor": dados["cor"],
            "hover_individual": hover_individual,
            "is_sim": False,
        })

# --- 4.2 Ponto da simulação do usuário (se ativo) ---
ponto_simulacao = None
if estados_visibilidade.get("Sua Simulação", True):
    x_sim_cand = x_onda[np.isclose(y_onda, icss_simulado, atol=0.5)]
    if len(x_sim_cand) > 0:
        x_sim = x_sim_cand[0]

        if icss_simulado >= 80: cat_sim = "Eutopia"
        elif icss_simulado >= 50: cat_sim = "Transição Eutópica"
        elif icss_simulado >= 30: cat_sim = "Transição Distópica"
        else: cat_sim = "Distopia"

        hover_sim_individual = (
            f"<span style='color:#111111;'>"
            f"<b style='font-size:16px;'>Sua Simulação</b><br><br>"
            f"IDH Estimado (Sen): <b>{idh}</b><br>"
            f"Liberdade (Orwell): <b>{liberdade}</b><br>"
            f"Democracia (Acton): <b>{democracia}</b><br>"
            f"Gini Bruto (Marx): <b>{gini:.1f}</b><br>"
            f"Igualdade Distributiva: <b>{100 - gini:.1f}</b><br><br>"
            f"</span>"
            f"<span style='color:purple; font-size:15px;'>"
            f"<b>ICSS Final: {icss_simulado:.2f}</b><br>"
            f"<b>{cat_sim.upper()}</b></span>"
        )

        ponto_simulacao = {
            "nome": "Sua Simulação",
            "x": x_sim,
            "y": icss_simulado,
            "cor": "purple",
            "hover_individual": hover_sim_individual,
            "is_sim": True,
        }

# --- 4.3 Junta todos os pontos visíveis e agrupa os próximos ---
todos_pontos = pontos_historicos + ([ponto_simulacao] if ponto_simulacao else [])
grupos = agrupar_pontos_proximos(todos_pontos, RAIO_PROXIMIDADE)

hover_combinado = {}
for indices in grupos.values():
    if len(indices) > 1:
        textos = [todos_pontos[i]["hover_individual"] for i in indices]
        combinado = DIVISOR_HOVER.join(textos)
    else:
        combinado = todos_pontos[indices[0]]["hover_individual"]
    for i in indices:
        hover_combinado[i] = combinado

# --- 4.4 Plota os pontos históricos ---
for i, ponto in enumerate(pontos_historicos):
    fig.add_trace(go.Scatter(
        x=[ponto["x"]], y=[ponto["y"]],
        mode='markers+text',
        marker=dict(color=ponto["cor"], size=16, line=dict(color='white', width=1)),
        text=[ponto["nome"].split(" (")[0]],
        textposition="top center",
        textfont=dict(color=ponto["cor"], size=13, family="Arial Black"),
        hovertemplate=hover_combinado[i] + "<extra></extra>",
        hoverlabel=dict(bgcolor="white", bordercolor=ponto["cor"], font=dict(color="black"))
    ))

# --- 4.5 Plota o ponto da simulação ---
if ponto_simulacao:
    idx_sim = len(pontos_historicos)
    fig.add_trace(go.Scatter(
        x=[ponto_simulacao["x"]], y=[ponto_simulacao["y"]],
        mode='markers+text',
        marker=dict(color='purple', size=24, symbol='star', line=dict(color='black', width=1)),
        text=["Sua Simulação"],
        textposition="bottom center",
        textfont=dict(color='purple', size=14, family="Arial Black"),
        hovertemplate=hover_combinado[idx_sim] + "<extra></extra>",
        hoverlabel=dict(bgcolor="white", bordercolor="purple", font=dict(color="black"))
    ))

# Formatação visual do Layout do Gráfico
fig.update_layout(
    title=dict(text="Evolução Histórica das Estruturas de Poder", font=dict(size=20)),
    xaxis_title="Tempo Histórico (Ascensão e Declínio)",
    yaxis_title="Qualidade Social e Moral (0 a 100)",
    yaxis=dict(range=[-10, 110]),
    xaxis=dict(showticklabels=False),
    plot_bgcolor="white",
    showlegend=False,
    margin=dict(l=20, r=20, t=50, b=20),
    hovermode='closest',
    hoverdistance=20,
)

fig.add_hline(y=100, line_dash="dash", line_color="green", opacity=0.4, annotation_text="Eixo Utópico (More)")
fig.add_hline(y=0, line_dash="dash", line_color="red", opacity=0.4, annotation_text="Eixo Distópico (Hayek/Marx)")
fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='lightgray', griddash='dot')
fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='lightgray', griddash='dot')

# --- 5. Colunas (Gráfico e Legenda Lateral) ---
col_grafico, col_legenda = st.columns([4, 1])

with col_grafico:
    st.plotly_chart(fig, use_container_width=True)

with col_legenda:
    st.markdown("<div style='margin-top: 60px;'></div>", unsafe_allow_html=True)
    st.markdown("### Cores e Fases")
    st.markdown("""
    <div style='font-size: 15px; line-height: 1.8;'>
        <span style='color:green; font-size: 20px;'>●</span> <b>Verde</b><br><i>(Eutopia)</i><br><br>
        <span style='color:#D4AC0D; font-size: 20px;'>●</span> <b>Amarelo</b><br><i>(Transição Eutópica)</i><br><br>
        <span style='color:red; font-size: 20px;'>●</span> <b>Vermelho</b><br><i>(Transição Distópica)</i><br><br>
        <span style='color:black; font-size: 20px;'>●</span> <b>Preto</b><br><i>(Distopia)</i>
    </div>
    """, unsafe_allow_html=True)

# 6. Legenda de Dados Fixa (Exibe apenas os países ativos)
st.markdown("---")
st.markdown("### Legenda Metodológica dos Países/Regimes (dados referentes a 2020-2024)")

paises_ativos = {nome: dados for nome, dados in paises.items() if estados_visibilidade.get(nome, True)}

if paises_ativos:
    tabela_md = "| Regime / País | IDH Estimado (Sen) | Liberdade (Orwell) | Democracia (Acton) | Gini (Marx) | **ICSS Final** |\n"
    tabela_md += "| :--- | :---: | :---: | :---: | :---: | :---: |\n"

    for nome, dados in paises_ativos.items():
        tabela_md += f"| **{nome}** | {dados['idh']:.1f}/100 | {dados['liberdade']:.1f}/100 | {dados['democracia']:.1f}/100 | {dados['gini_bruto']:.1f}/100 | **{dados['icss']:.2f}** |\n"

    st.markdown(tabela_md)
else:
    st.info("Nenhum país selecionado no momento.")
