# Orienta+ 🏥

> **Navegação inteligente dentro de hospitais** utilizando agentes inteligentes e algoritmo A\*

Orienta+ é um sistema baseado em agentes inteligentes que calcula a **rota ótima** entre dois setores de um hospital, exibindo distância, tempo estimado e passo a passo visual. Quando um corredor está bloqueado, o agente **recalcula automaticamente** a rota pelo caminho alternativo disponível.

---

## Funcionalidades

| Funcionalidade | Descrição |
|---|---|
| **Rota ótima** | A\* garante o caminho de menor custo entre dois pontos do hospital |
| **Replanejamento** | Corredor bloqueado? O agente recalcula automaticamente |
| **Tempo estimado** | Distância e tempo de deslocamento exibidos ao usuário |
| **Mapa visual** | Grafo hospitalar renderizado com rota destacada |
| **Passo a passo** | Instruções detalhadas de cada trecho do percurso |

---

## Tecnologias

- **Python 3.10+**
- **NetworkX** — modelagem e renderização do grafo hospitalar
- **Streamlit** — interface web interativa
- **Matplotlib** — visualização do mapa

A\* foi implementado **do zero** em `agente.py` sem uso de bibliotecas de busca.

---

## Como executar

### 1. Clone o repositório

```bash
git clone https://github.com/<seu-usuario>/orienta-plus.git
cd orienta-plus
```

### 2. Instale as dependências

```bash
pip install -r requirements.txt
```

### 3. Execute a aplicação

```bash
streamlit run app.py
```

A interface abrirá automaticamente em `http://localhost:8501`.

---

## Estrutura do Projeto

```
orienta-plus/
├── agente.py          # Agente de navegação + A* implementado do zero
├── app.py             # Interface Streamlit
├── requirements.txt   # Dependências
└── README.md
```

---

## Arquitetura do Agente

O agente é do tipo **reativo baseado em objetivos** (goal-based agent — Russell & Norvig):

- **Percepção:** origem, destino e corredores bloqueados informados pelo usuário
- **Base de conhecimento:** grafo estático do hospital (nós = setores, arestas = corredores ponderados por distância em metros)
- **Processo de decisão:** executa A\* com heurística euclidiana
- **Ação:** retorna rota ótima, distância total e tempo estimado; se bloqueios tornarem a rota impossível, informa o usuário

### Por que A\*?

| Critério | Busca Gulosa | A\* |
|---|---|---|
| Função avaliada | h(n) apenas | g(n) + h(n) |
| Garante ótimo? | ✗ | ✓ |
| Completo? | ✗ | ✓ |
| Heurística | Euclidiana | Euclidiana |

A heurística euclidiana é **admissível** no grafo hospitalar porque nunca superestima o custo real (a distância em linha reta é sempre ≤ ao caminho pelos corredores).

---

## Equipe

Anna Cristina · Eduarda Cristina · Eduardo Alberto

**Disciplina:** Inteligência Artificial — Engenharia de Software  
**Instituição:** Católica de Santa Catarina
