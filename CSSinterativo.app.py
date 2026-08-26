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
# O ICSS será calculado automaticamente logo abaixo para evitar erros matemáticos
paises = {
    "Suíça (2020-2024)": {"cor": "green", "x_pos": 0.8, "idh": 96, "liberdade": 91, "democracia": 85, "gini_bruto": 66},
    "Nova Zelândia (2020-2024)": {"cor": "green", "x_pos": 1.2, "idh": 94, "liberdade": 91, "democracia": 80, "gini_bruto": 67},
    "Brasil (2020-2024)": {"cor": "#D4AC0D", "x_pos": 0.4, "idh": 76, "liberdade": 72, "democracia": 71, "gini_bruto": 48},
    "Venezuela (2020-2024)": {"cor": "red", "x_pos": 2.4, "idh": 76, "liberdade": 41, "democracia": 5, "gini_bruto": 49},
    "Coreia do Norte (2020-2024 Estimativa)": {"cor": "black", "x_pos": 2.7, "idh": 62, "liberdade": 3, "democracia": 10, "gini_bruto": 50},
    "Alemanha Nazista (1933-45)": {"cor": "black", "x_pos": 2.9, "idh": 45, "liberdade": 0, "democracia": 0, "gini_bruto": 45},
    "Itália Fascista (1922-43)": {"cor": "black", "x_pos": 3.2, "idh": 40, "liberdade": 5, "democracia": 0, "gini_bruto": 45}
}

# Calculando o ICSS para cada país de forma dinâmica baseado na fórmula
for nome, dados in paises.items():
    gini_bruto = 100 - dados["gini_bruto"]
    dados["icss"] = calcular_icss(dados["idh"], dados["liberdade"], dados["democracia"], gini_bruto)


# 3. Construção da Barra Lateral (Inputs Interativos)
st.sidebar.header("Simule sua Sociedade")
st.sidebar.markdown("Ajuste os parâmetros abaixo para calcular o ICSS e posicionar sua simulação no gráfico.")

# Controles Deslizantes baseados nos autores
idh = st.sidebar.slider("IDH (Sen) - Ajustado", 0.0, 100.0, 76.0, 0.1)
liberdade = st.sidebar.slider("Liberdade Civil (Orwell)", 0.0, 100.0, 72.0, 1.0)
democracia = st.sidebar.slider("Democracia (Acton) - Ajustada", 0.0, 100.0, 71.0, 0.1)
gini = st.sidebar.slider("Índice de Gini (Desigualdade bruta)", 0.0, 100.0, 52.0, 0.1)

# Lógica Matemática do CSS aplicada à simulação
gini_brutoertido = 100 - gini
icss_simulado = calcular_icss(idh, liberdade, democracia, gini)

st.sidebar.markdown("---")
st.sidebar.subheader(f"🏆 Seu ICSS Final: {icss_simulado:.2f}")

# Feedback dinâmico da Simulação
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

# Plotando a linha da onda
fig.add_trace(go.Scatter(
    x=x_onda, y=y_onda, 
    mode='lines', 
    line=dict(color='royalblue', width=3),
    hoverinfo='skip'
))

# Função para categorizar dinamicamente pelo código de cor
def obter_categoria(cor):
    if cor == "green": return "Eutopia"
    elif cor == "#D4AC0D": return "Transição Eutópica"
    elif cor == "red": return "Transição Distópica"
    else: return "Distopia"

# Plotando os regimes históricos na curva
for nome, dados in paises.items():
    icss = dados["icss"]
    # Busca a posição X na curva onde o Y é mais próximo do ICSS calculado
    x_candidatos = x_onda[np.isclose(y_onda, icss, atol=0.5)]
    
    if len(x_candidatos) > 0:
        x_ponto = x_candidatos[np.argmin(np.abs(x_candidatos - (dados["x_pos"] * np.pi)))]
        categoria_texto = obter_categoria(dados["cor"])
        
        # Formatando a caixinha interativa (Hover)
        hover_texto = (
            f"<span style='color:#111111;'>"
            f"<b style='font-size:16px;'>{nome}</b><br><br>"
            f"IDH Estimado (Sen): <b>{dados['idh']}</b><br>"
            f"Liberdade (Orwell): <b>{dados['liberdade']}</b><br>"
            f"Democracia (Acton): <b>{dados['democracia']}</b><br>"
            f"Gini Invertido (Marx): <b>{dados['gini_bruto']}</b><br><br>"
            f"</span>"
            f"<span style='color:{dados['cor']}; font-size:15px;'>"
            f"<b>ICSS Final: {icss:.2f}</b><br>"
            f"<b>{categoria_texto.upper()}</b></span>"
        )
        
        fig.add_trace(go.Scatter(
            x=[x_ponto], y=[icss],
            mode='markers+text',
            marker=dict(color=dados["cor"], size=16, line=dict(color='white', width=1)),
            text=[nome.split(" (")[0]], # Exibe no gráfico apenas o nome principal sem a data
            textposition="top center",
            textfont=dict(color=dados["cor"], size=13, family="Arial Black"),
            hovertemplate=hover_texto + "<extra></extra>",
            hoverlabel=dict(
                bgcolor="white", 
                bordercolor=dados["cor"], 
                font=dict(color="black")  
            )
        ))

# Plotando a Simulação Interativa do Usuário
x_sim_cand = x_onda[np.isclose(y_onda, icss_simulado, atol=0.5)]
if len(x_sim_cand) > 0:
    x_sim = x_sim_cand[0] 
    
    # Define categoria da simulação baseada na pontuação
    if icss_simulado >= 80: cat_sim = "Eutopia"
    elif icss_simulado >= 50: cat_sim = "Transição Eutópica"
    elif icss_simulado >= 30: cat_sim = "Transição Distópica"
    else: cat_sim = "Distopia"
    
    hover_simulacao = (
        f"<span style='color:#111111;'>"
        f"<b style='font-size:16px;'>Sua Simulação</b><br><br>"
        f"IDH Estimado (Sen): <b>{idh}</b><br>"
        f"Liberdade (Orwell): <b>{liberdade}</b><br>"
        f"Democracia (Acton): <b>{democracia}</b><br>"
        f"Gini Invertido (Marx): <b>{gini_brutoertido:.1f}</b><br><br>"
        f"</span>"
        f"<span style='color:purple; font-size:15px;'>"
        f"<b>ICSS Final: {icss_simulado:.2f}</b><br>"
        f"<b>{cat_sim.upper()}</b></span>"
    )

    fig.add_trace(go.Scatter(
        x=[x_sim], y=[icss_simulado],
        mode='markers+text',
        marker=dict(color='purple', size=24, symbol='star', line=dict(color='black', width=1)),
        text=["Sua Simulação"],
        textposition="bottom center",
        textfont=dict(color='purple', size=14, family="Arial Black"),
        hovertemplate=hover_simulacao + "<extra></extra>",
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
    xaxis=dict(showticklabels=False), # Oculta os números do eixo X
    plot_bgcolor="white",
    showlegend=False, # Oculta a legenda flutuante padrão
    margin=dict(l=20, r=20, t=50, b=20),
    # --- AJUSTE SOLICITADO ---
    # 'x' faz o Plotly comparar todos os pontos próximos da posição X do cursor
    # e exibir a caixinha de hover de CADA UM simultaneamente (em vez de só o mais próximo).
    hovermode='x',
    # Aumenta a "área de captura" do hover (em pixels) para pegar pontos que estão
    # visualmente próximos mas não exatamente na mesma coordenada X.
    hoverdistance=60,
)

# Linha vertical de referência que acompanha o cursor, reforçando visualmente
# quais pontos estão sendo comparados no momento (efeito parecido com o da imagem de referência)
fig.update_xaxes(
    showspikes=True,
    spikemode='across',
    spikesnap='cursor',
    spikecolor='rgba(100,100,100,0.4)',
    spikethickness=1,
    spikedash='dot',
)

# Adicionando Linhas de Eixo (Utopia e Distopia)
fig.add_hline(y=100, line_dash="dash", line_color="green", opacity=0.4, annotation_text="Eixo Utópico (More)")
fig.add_hline(y=0, line_dash="dash", line_color="red", opacity=0.4, annotation_text="Eixo Distópico (Hayek/Marx)")

# Grades de fundo
fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='lightgray', griddash='dot')
fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='lightgray', griddash='dot')

# --- 5. Criação das Colunas (Gráfico e Legenda Lateral) ---
col_grafico, col_legenda = st.columns([4, 1])

# Renderiza o gráfico na coluna principal
with col_grafico:
    st.plotly_chart(fig, use_container_width=True)

# Renderiza a legenda customizada na coluna lateral menor
with col_legenda:
    st.markdown("<div style='margin-top: 60px;'></div>", unsafe_allow_html=True) # Espaçamento para alinhar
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
| **Suíça** (2020-2024)| 96 | 91 | 85 | 66 | **90.5** |
| **Nova Zelândia (2020-2024)** | 94 | 91 | 80 | 67 | **88.1** |
| **Brasil (2020-2024)** | 76 | 72 | 71 | 48 | **72.7** |
| **Venezuela (2020-2024)** | 76 | 41 | 5 | 49 | **40.4** |
| **Coreia do Norte (2020-2024 Estimativa)** | 62 | 3 | 10 | 50 | **24.7** |
| **Alemanha Nazista (1933-45)** | 45 | 0 | 0 | 45 | **14.7** |
| **Itália Fascista (1922-43)** | 50 | 5 | 0 | 45 | **14.7** |
""")
