import streamlit as st
import networkx as nx
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

from agente import AgenteNavegacao, HOSPITAL_NOS, HOSPITAL_ARESTAS

st.set_page_config(page_title="Orienta+", page_icon="🏥", layout="wide")

st.markdown("""
<style>
    .metric-box {
        background: #112240; border: 1px solid #00d4aa;
        border-radius: 10px; padding: 16px; text-align: center; margin: 6px 0;
    }
    .metric-value { font-size: 2rem; font-weight: bold; color: #00d4aa; }
    .metric-label { font-size: 0.85rem; color: #8892b0; }
    .step-box {
        background: #112240; border-left: 4px solid #00d4aa;
        padding: 8px 14px; border-radius: 4px; margin: 4px 0;
        color: #ccd6f6; font-size: 0.95rem;
    }
    .alert-box {
        background: #2d1b1b; border: 1px solid #ff6b6b;
        border-radius: 8px; padding: 12px; color: #ff6b6b;
    }
    .success-box {
        background: #1b2d25; border: 1px solid #00d4aa;
        border-radius: 8px; padding: 12px; color: #00d4aa;
    }
    .warn-box {
        background: #2d2510; border: 1px solid #ffaa00;
        border-radius: 8px; padding: 10px 14px; color: #ffaa00; margin: 6px 0;
    }
    .corredor-card {
        background: #112240; border: 1px solid #1e3a5f;
        border-radius: 8px; padding: 10px 14px; margin: 4px 0; color: #ccd6f6;
    }
    .corredor-bloqueado {
        background: #2d1b1b; border: 1px solid #ff4444;
        border-radius: 8px; padding: 10px 14px; margin: 4px 0; color: #ff6b6b;
    }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Estado da sessão
# ---------------------------------------------------------------------------
if "agente" not in st.session_state:
    st.session_state.agente = AgenteNavegacao()
if "corredores_bloqueados" not in st.session_state:
    st.session_state.corredores_bloqueados = set()

agente: AgenteNavegacao = st.session_state.agente

def sincronizar_bloqueios():
    agente.limpar_bloqueios()
    for nome in st.session_state.corredores_bloqueados:
        agente.bloquear_corredor(nome)

sincronizar_bloqueios()

# Mapa nome_corredor -> (a, b)
MAPA_CORREDORES = {nome: (a, b) for a, b, _, nome in HOSPITAL_ARESTAS}

# ---------------------------------------------------------------------------
# Cabeçalho
# --------------------------------------------------------------------------

aba_usuario, aba_admin = st.tabs(["🧭 Navegação", "🔒 Painel Administrativo"])

# ===========================================================================
# ABA USUÁRIO
# ===========================================================================
with aba_usuario:
    col_left, col_right = st.columns([1, 2], gap="large")

    with col_left:
        st.markdown("### 📍 Para onde você quer ir?")
        nos = sorted(HOSPITAL_NOS.keys())
        origem = st.selectbox("Você está em:", nos, index=nos.index("Recepção"))
        destino = st.selectbox("Destino:", nos, index=nos.index("Laboratório"))

        if st.session_state.corredores_bloqueados:
            st.markdown(
                '<div class="warn-box">⚠️ Há restrições de acesso ativas. '
                'O sistema calculará a melhor rota disponível.</div>',
                unsafe_allow_html=True,
            )

        calcular = st.button("🔍 Encontrar Rota", use_container_width=True, type="primary")

    resultado = None
    if calcular:
        resultado = agente.navegar(origem, destino)
        st.session_state.resultado = resultado
        st.session_state.ultima_origem = origem
        st.session_state.ultima_destino = destino
    elif "resultado" in st.session_state:
        resultado = st.session_state.resultado
        origem = st.session_state.get("ultima_origem", origem)
        destino = st.session_state.get("ultima_destino", destino)

    # Arestas para colorir mapa
    arestas_bloq = set()
    for nome in st.session_state.corredores_bloqueados:
        a, b = MAPA_CORREDORES[nome]
        arestas_bloq.add(frozenset({a, b}))

    arestas_rota = set()
    if resultado and resultado.get("caminho"):
        c = resultado["caminho"]
        for i in range(len(c) - 1):
            arestas_rota.add(frozenset({c[i], c[i+1]}))

    with col_right:
        st.markdown("### 🗺️ Mapa do Hospital")

        G = nx.Graph()
        for no, pos_no in HOSPITAL_NOS.items():
            G.add_node(no, pos=pos_no)
        for a, b, peso, nome in HOSPITAL_ARESTAS:
            G.add_edge(a, b, weight=peso, label=nome)

        pos = {no: coord for no, coord in HOSPITAL_NOS.items()}

        cor_nos = []
        for no in G.nodes():
            if resultado and no in resultado.get("caminho", []):
                if no == resultado["caminho"][0]:
                    cor_nos.append("#00ff99")
                elif no == resultado["caminho"][-1]:
                    cor_nos.append("#ff6b6b")
                else:
                    cor_nos.append("#00d4aa")
            else:
                cor_nos.append("#1e3a5f")

        cor_arestas, largura_arestas = [], []
        for a, b in G.edges():
            fs = frozenset({a, b})
            if fs in arestas_bloq:
                cor_arestas.append("#ff4444")
                largura_arestas.append(3)
            elif fs in arestas_rota:
                cor_arestas.append("#00d4aa")
                largura_arestas.append(4)
            else:
                cor_arestas.append("#2d4a6b")
                largura_arestas.append(1.5)

        # Labels das arestas: nome do corredor
        edge_labels = {}
        for a, b, peso, nome in HOSPITAL_ARESTAS:
            edge_labels[(a, b)] = nome

        fig, ax = plt.subplots(figsize=(10, 6))
        fig.patch.set_facecolor("#0d1b2a")
        ax.set_facecolor("#0d1b2a")
        nx.draw_networkx_nodes(G, pos, ax=ax, node_color=cor_nos, node_size=700, alpha=0.95)
        nx.draw_networkx_labels(G, pos, ax=ax, font_color="#ffffff", font_size=7.5, font_weight="bold")
        nx.draw_networkx_edges(G, pos, ax=ax, edge_color=cor_arestas, width=largura_arestas, alpha=0.9)
        nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, ax=ax,
                                      font_color="#8892b0", font_size=6)
        legenda = [
            mpatches.Patch(color="#00ff99", label="Você está aqui"),
            mpatches.Patch(color="#ff6b6b", label="Destino"),
            mpatches.Patch(color="#00d4aa", label="Rota sugerida"),
            mpatches.Patch(color="#ff4444", label="Acesso restrito"),
            mpatches.Patch(color="#1e3a5f", label="Setor"),
        ]
        ax.legend(handles=legenda, loc="lower left", facecolor="#112240",
                  labelcolor="#ccd6f6", fontsize=8, framealpha=0.9)
        ax.axis("off")
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)

    st.divider()
    if resultado is None:
        st.info("Selecione sua localização e destino, depois clique em **Encontrar Rota**.")
    elif not resultado["sucesso"]:
        st.markdown(
            '<div class="alert-box">⚠️ Não foi possível encontrar uma rota disponível. '
            'Por favor, dirija-se à recepção para orientação.</div>',
            unsafe_allow_html=True,
        )
    else:
        m1, m2 = st.columns(2, gap="large")
        with m1:
            st.markdown(f'<div class="metric-box"><div class="metric-value">{resultado["distancia_m"]}m</div>'
                        f'<div class="metric-label">Distância total</div></div>', unsafe_allow_html=True)
        with m2:
            st.markdown(f'<div class="metric-box"><div class="metric-value">{resultado["tempo_min"]} min</div>'
                        f'<div class="metric-label">Tempo estimado</div></div>', unsafe_allow_html=True)

        st.markdown("#### 🧭 Siga este caminho")
        caminho = resultado["caminho"]
        for i, no in enumerate(caminho):
            if i == 0:
                icone, label = "🟢", f"<b>Você está aqui:</b> {no}"
            elif i == len(caminho) - 1:
                icone, label = "🔴", f"<b>Destino:</b> {no}"
            else:
                icone, label = f"{i}️⃣", f"Siga para: <b>{no}</b>"

            if i < len(caminho) - 1:
                prox = caminho[i + 1]
                trecho_info = next(
                    ((p, n) for a, b, p, n in HOSPITAL_ARESTAS
                     if (a == no and b == prox) or (a == prox and b == no)), (None, None)
                )
                if trecho_info[0]:
                    label += f" &nbsp;<span style='color:#8892b0'>via {trecho_info[1]} ({trecho_info[0]}m)</span>"

            st.markdown(f'<div class="step-box">{icone} {label}</div>', unsafe_allow_html=True)

        if st.session_state.corredores_bloqueados:
            st.markdown(
                '<div class="success-box">🔄 Rota recalculada considerando as restrições de acesso ativas.</div>',
                unsafe_allow_html=True,
            )

# ===========================================================================
# ABA ADMIN
# ===========================================================================
with aba_admin:
    st.markdown("### 🔒 Painel Administrativo — Controle de Acesso")
    st.caption("Marque os corredores com acesso restrito. As rotas serão recalculadas automaticamente.")
    st.divider()

    st.markdown("#### 🚧 Corredores do hospital")

    novos_bloqueados = set()
    cols = st.columns(2)

    for i, (a, b, dist, nome) in enumerate(HOSPITAL_ARESTAS):
        col = cols[i % 2]
        bloqueado = nome in st.session_state.corredores_bloqueados
        label = f"🔴 **{nome}**" if bloqueado else f"**{nome}**"
        caption = f"{a} ↔ {b} · {dist}m"

        with col:
            checked = st.checkbox(label, value=bloqueado, key=f"chk_{nome}", help=caption)
            st.caption(caption)
            if checked:
                novos_bloqueados.add(nome)

    if novos_bloqueados != st.session_state.corredores_bloqueados:
        st.session_state.corredores_bloqueados = novos_bloqueados
        sincronizar_bloqueios()
        if "resultado" in st.session_state:
            del st.session_state.resultado
        st.rerun()

st.divider()
st.caption(
    "Orienta+ v0.1 · Anna Cristina · Eduarda Cristina · Eduardo Alberto · "
    "Inteligência Artificial — Engenharia de Software · Católica de Santa Catarina"
)