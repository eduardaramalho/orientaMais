import heapq
import math
from typing import Optional


# ---------------------------------------------------------------------------
# Definição do grafo hospitalar
# ---------------------------------------------------------------------------

HOSPITAL_NOS = {
    "Recepção":         (0,   0),
    "Triagem":          (10,  0),
    "Farmácia":         (20,  0),
    "Corredor Central": (10, -10),
    "Sala de Exames":   (20, -10),
    "Laboratório":      (20, -20),
    "Raio-X":           (0,  -10),
    "UTI":              (30,  0),
    "Pronto-Socorro":   (30, -10),
    "Pediatria":        (30, -20),
}

# (nó_a, nó_b, distância_em_metros, nome_do_corredor)
HOSPITAL_ARESTAS = [
    ("Recepção",         "Triagem",           10, "Corredor A"),
    ("Recepção",         "Corredor Central",  14, "Corredor B"),
    ("Recepção",         "Raio-X",            10, "Corredor C"),
    ("Triagem",          "Farmácia",          10, "Corredor D"),
    ("Triagem",          "Corredor Central",  10, "Corredor E"),
    ("Farmácia",         "UTI",               10, "Corredor F"),
    ("Farmácia",         "Sala de Exames",    14, "Corredor G"),
    ("Corredor Central", "Sala de Exames",    10, "Corredor H"),
    ("Corredor Central", "Raio-X",            10, "Corredor I"),
    ("Sala de Exames",   "Laboratório",       10, "Corredor J"),
    ("Sala de Exames",   "Pronto-Socorro",    10, "Corredor K"),
    ("UTI",              "Pronto-Socorro",    10, "Corredor L"),
    ("Pronto-Socorro",   "Pediatria",         10, "Corredor M"),
    ("Laboratório",      "Pediatria",         10, "Corredor N"),
]

VELOCIDADE_M_POR_MIN = 10  # ~0,6 km/h — caminhada tranquila em corredor hospitalar


# ---------------------------------------------------------------------------
# Construção do grafo como dicionário de adjacência
# ---------------------------------------------------------------------------

def construir_grafo(arestas: list, bloqueios: set = None) -> dict:
    """Retorna dicionário: nó -> lista de (vizinho, peso)"""
    bloqueios = bloqueios or set()
    grafo = {no: [] for no in HOSPITAL_NOS}
    for a, b, peso, nome in arestas:
        if nome not in bloqueios:
            grafo[a].append((b, peso))
            grafo[b].append((a, peso))
    return grafo


# ---------------------------------------------------------------------------
# Heurística: distância euclidiana entre dois nós
# ---------------------------------------------------------------------------

def heuristica(no_atual: str, destino: str) -> float:
    x1, y1 = HOSPITAL_NOS[no_atual]
    x2, y2 = HOSPITAL_NOS[destino]
    return math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)


# ---------------------------------------------------------------------------
# A* implementado do zero
# ---------------------------------------------------------------------------

def a_estrela(grafo: dict, origem: str, destino: str) -> tuple[Optional[list], float]:
    fila = []
    g_inicial = 0
    f_inicial = g_inicial + heuristica(origem, destino)
    heapq.heappush(fila, (f_inicial, g_inicial, origem, [origem]))

    visitados: dict[str, float] = {}

    while fila:
        f, g, atual, caminho = heapq.heappop(fila)

        if atual == destino:
            return caminho, g

        if atual in visitados and visitados[atual] <= g:
            continue
        visitados[atual] = g

        for vizinho, peso in grafo.get(atual, []):
            g_novo = g + peso
            if vizinho not in visitados or g_novo < visitados.get(vizinho, math.inf):
                f_novo = g_novo + heuristica(vizinho, destino)
                heapq.heappush(fila, (f_novo, g_novo, vizinho, caminho + [vizinho]))

    return None, math.inf


# ---------------------------------------------------------------------------
# Interface do Agente
# ---------------------------------------------------------------------------

class AgenteNavegacao:
    """
    Agente reativo baseado em objetivos.
    Percebe: origem, destino, corredores bloqueados (por nome).
    Age: calcula rota ótima via A*.
    """

    def __init__(self):
        self.bloqueios: set = set()  # conjunto de nomes de corredor

    def bloquear_corredor(self, nome: str):
        self.bloqueios.add(nome)

    def desbloquear_corredor(self, nome: str):
        self.bloqueios.discard(nome)

    def limpar_bloqueios(self):
        self.bloqueios.clear()

    def navegar(self, origem: str, destino: str) -> dict:
        if origem == destino:
            return {
                "caminho": [origem],
                "distancia_m": 0,
                "tempo_min": 0,
                "sucesso": True,
                "mensagem": "Você já está no destino.",
            }

        grafo = construir_grafo(HOSPITAL_ARESTAS, self.bloqueios)
        caminho, custo = a_estrela(grafo, origem, destino)

        if caminho is None:
            return {
                "caminho": [],
                "distancia_m": 0,
                "tempo_min": 0,
                "sucesso": False,
                "mensagem": "Nenhuma rota encontrada.",
            }

        tempo = round(custo / VELOCIDADE_M_POR_MIN, 1)
        return {
            "caminho": caminho,
            "distancia_m": custo,
            "tempo_min": tempo,
            "sucesso": True,
            "mensagem": "Rota calculada com sucesso.",
        }