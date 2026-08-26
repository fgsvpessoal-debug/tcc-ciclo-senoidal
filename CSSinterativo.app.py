import streamlit as st
import numpy as np
import plotly.graph_objects as go

# 1. Configuração Inicial da Página
st.set_page_config(page_title="Ciclo Senoidal Social", layout="wide")

st.title("Dashboard Analítico: Ciclo Senoidal Social (CSS)")
st.markdown("Ferramenta metodológica para análise empírica de regimes históricos e contemporâneos, mapeando a oscilação entre Utopia e Distopia. (dados referente a 2020-2024)")

# Função da nova fórmula do ICSS
def calcular_icss(idh, liberdade, democracia, gini_bruto):
    return ((idh + liberdade + democracia) / 3) - (gini_bruto / 200)

# 2. Base de Dados Históricos (Atualizada conforme a planilha)
paises = {
    "Suíça (2020-2024)": {"cor": "green", "x_pos": 0.8, "idh": 96, "liberdade": 91, "democracia": 85, "gini_bruto": 66},
    "Nova Zelândia (2020-2024)": {"cor": "green", "x_pos": 1.2, "idh": 94, "liberdade": 91, "democracia": 80, "gini_bruto": 67},
    "Brasil (2020-2024)": {"cor": "#D4AC0D", "x_pos": 0.4, "idh": 76, "liberdade": 72, "democracia": 71, "gini_bruto": 48},
    "Venezuela (2020-2024)": {"cor": "red", "x_pos": 2.4, "idh": 76, "liberdade": 41, "democracia": 5, "gini_bruto": 49},
    "Coreia do Norte (2020-2024 Estimativa)": {"cor": "black", "x_pos": 2.7, "idh": 62, "liberdade": 3, "democracia": 10, "gini_bruto": 50},
    "Alemanha Nazista (1933-45 Estimativa)": {"cor": "black", "x_pos": 2.9, "idh": 45, "liberdade": 0, "democracia": 0, "gini_bruto": 45},
    "Itália Fascista (1922-43 Estimativa)": {"cor": "black", "x_pos": 3.2, "idh": 40, "liberdade": 5, "democracia": 0, "gini_bruto": 45}
}

for nome, dados in paises.items():
    dados["icss"] = calcular_icss(
        dados["idh"],
        dados["liberdade"],
        dados["democracia"],
        dados["gini_bruto"]
    )

# 3. Barra Lateral (Inputs Interativos)
st.sidebar.header("Simule sua Sociedade")
st.sidebar.markdown("Ajuste os parâmetros abaixo para calcular o ICSS e posicionar sua simulação no gráfico.")

idh = st.sidebar.slider("IDH (Sen) - Ajustado", 0.0, 100.0, 76.0, 0.1)
liberdade = st.sidebar.slider("Liberdade Civil (Orwell)", 0.0, 100.0, 72.0, 1.0)
democracia = st.sidebar.slider("Democracia (Acton) - Ajustada", 0.0, 100.0, 71.0, 0.1)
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
# NOVO: agrupamento de pontos próximos para exibir múltiplas caixas de hover
# ============================================================================
# RAIO_PROXIMIDADE define o tamanho da "hitbox" invisível ao redor de cada
# ponto (em espaço normalizado, considerando a escala real dos dois eixos).
# Aumente o valor para juntar pontos mais afastados; diminua para ser mais
# restritivo (só juntar pontos quase sobrepostos).
RAIO_PROXIMIDADE = 0.07
X_RANGE = 4 * np.pi          # extensão total do eixo X
Y_RANGE = 120                 # extensão total do eixo Y (-10 a 110)

def distancia_normalizada(p1, p2):
    dx = (p1["x"] - p2["x"]) / X_RANGE
    dy = (p1["y"] - p2["y"]) / Y_RANGE
    return np.sqrt(dx ** 2 + dy ** 2)

def agrupar_pontos_proximos(pontos, raio):
    """Agrupa (transitivamente, via union-find) pontos cuja distância
    normalizada é menor ou igual a 'raio'."""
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

# --- 4.1 Coleta de todos os pontos (históricos) antes de plotar ---
pontos_historicos = []
for nome, dados in paises.items():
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
            f"Gini Bruto (Marx): <b>{dados['gini_bruto']}</b><br><br>"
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

# --- 4.2 Ponto da simulação do usuário ---
x_sim_cand = x_onda[np.isclose(y_onda, icss_simulado, atol=0.5)]
ponto_simulacao = None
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
        f"Gini Bruto (Marx): <b>{gini:.1f}</b><br><br>"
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

# --- 4.3 Junta todos os pontos e agrupa os que estão próximos ---
todos_pontos = pontos_historicos + ([ponto_simulacao] if ponto_simulacao else [])
grupos = agrupar_pontos_proximos(todos_pontos, RAIO_PROXIMIDADE)

# Monta, para cada índice, o hover combinado com todos os pontos do seu grupo
hover_combinado = {}
for indices in grupos.values():
    if len(indices) > 1:
        textos = [todos_pontos[i]["hover_individual"] for i in indices]
        combinado = DIVISOR_HOVER.join(textos)
    else:
        combinado = todos_pontos[indices[0]]["hover_individual"]
    for i in indices:
        hover_combinado[i] = combinado

# --- 4.4 Plota os pontos históricos usando o hover (individual ou combinado) ---
for i, ponto in enumerate(pontos_historicos):
    fig.add_trace(go.Scatter(
        x=[ponto["x"]], y=[ponto["y"]],
        mode='markers+text',
        marker=dict(color=ponto["cor"], size=16, line=dict(color='white', width=1)),
        text=[ponto["nome"].split(" (")[0]],
        textposition="top center",
        textfont=dict(color=ponto["cor"], size=13, family="Arial Black"),
        hovertemplate=hover_combinado[i] + "<extra></extra>",
        hoverlabel=dict(
            bgcolor="white",
            bordercolor=ponto["cor"],
            font=dict(color="black")
        )
    ))

# --- 4.5 Plota o ponto da simulação usando o hover (individual ou combinado) ---
if ponto_simulacao:
    idx_sim = len(pontos_historicos)  # posição do ponto de simulação em todos_pontos
    fig.add_trace(go.Scatter(
        x=[ponto_simulacao["x"]], y=[ponto_simulacao["y"]],
        mode='markers+text',
        marker=dict(color='purple', size=24, symbol='star', line=dict(color='black', width=1)),
        text=["Sua Simulação"],
        textposition="bottom center",
        textfont=dict(color='purple', size=14, family="Arial Black"),
        hovertemplate=hover_combinado[idx_sim] + "<extra></extra>",
        hoverlabel=dict(
            bgcolor="white",
            bordercolor="purple",
            font=dict(color="black")
        )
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
    hoverdistance=20,  # em pixels: raio de captura do cursor sobre um marcador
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

# 6. Legenda de Dados Fixa (Abaixo do Gráfico)
st.markdown("---")
st.markdown("### Legenda Metodológica dos Países/Regimes (dados referente a 2020-2024)")
st.markdown("""
| Regime / País | IDH Estimado (Sen) | Liberdade (Orwell) | Democracia (Acton) | Gini (Marx) | **ICSS Final** |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Suíça** (2020-2024)| 96/100 | 91/100 | 85/100 | 66/100 | **90.5** |
| **Nova Zelândia (2020-2024)** | 94/100 | 91/100 | 80/100 | 67/100 | **88.1** |
| **Brasil (2020-2024)** | 76/100 | 72/100 | 71/100 | 48/100 | **72.7** |
| **Venezuela (2020-2024)** | 76/100 | 41/100 | 5/100 | 49/100 | **40.4** |
| **Coreia do Norte (2020-2024 Estimativa)** | 62/100 | 3/100 | 10/100 | 50/100 | **24.7** |
| **Alemanha Nazista (1933-45 Estimativa)** | 45/100 | 0/100 | 0/100 | 45/100 | **14.7** |
| **Itália Fascista (1922-43 Estimativa)** | 50/100 | 5/100 | 0/100 | 45/100 | **14.7** |
""")
