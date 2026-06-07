"""
data_generator.py

Gera os dados sinteticos dos municipios para os Cenarios A e C.

Optamos por dados sinteticos (permitido pela Secao 5 do enunciado) por garantirem
reprodutibilidade (semente fixa), controle exato do N exigido (5, 8, 10, 12, 20,
50, 100) e foco nas estruturas/algoritmos. A estrutura imita os dados reais:
tuplas de municipio, grafo esparso e conectado.

Cada municipio e a tupla (id_municipio, nome, indice_risco, custo_atendimento, populacao).
Peso da aresta: tempo de deslocamento em horas (Cenario A) ou custo de instalacao
em R$ mil (Cenario C).
"""

import os
import json
import random

try:
    from data_structures import Grafo
except ImportError:
    from src.data_structures import Grafo


RAIZ_PROJETO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASTA_PROCESSED = os.path.join(RAIZ_PROJETO, "data", "processed")


CONFIG_CENARIOS = {
    "A": {
        "nome_completo": "Enchentes no Rio Grande do Sul",
        "prefixo_id": 4300000,        # codigos IBGE do RS comecam com 43
        "sigla": "RS",
        "peso_min": 0.5,              # tempo entre cidades (horas)
        "peso_max": 6.0,
        "unidade_peso": "horas",
        "hub": "Porto Alegre",
    },
    "C": {
        "nome_completo": "Conectividade rural via satelite",
        "prefixo_id": 5000000,        # id sintetico (nao e IBGE real)
        "sigla": "RC",
        "peso_min": 50.0,             # custo de instalacao (R$ mil)
        "peso_max": 800.0,
        "unidade_peso": "R$ mil",
        "hub": "Backbone Nacional",
    },
}


def _gerar_vertices(cenario, n, rng):
    """Cria N municipios (tuplas). O municipio i=0 e o hub do cenario."""
    cfg = CONFIG_CENARIOS[cenario]
    vertices = []
    for i in range(n):
        id_municipio = cfg["prefixo_id"] + i
        nome = cfg["hub"] if i == 0 else f"{cfg['sigla']}-{i:03d}"
        indice_risco = round(rng.uniform(0.05, 0.95), 2)
        custo_atendimento = round(rng.uniform(200.0, 2000.0), 1)
        populacao = rng.randint(2000, 1500000)
        vertices.append(
            (id_municipio, nome, indice_risco, custo_atendimento, populacao)
        )
    return vertices


def _gerar_arestas(cenario, vertices, rng):
    """
    Gera arestas garantindo conectividade: primeiro uma arvore geradora aleatoria
    (N-1 arestas, liga cada novo municipio a um anterior), depois ~30% de rotas
    extras para criar caminhos alternativos que dao sentido a MST.
    """
    cfg = CONFIG_CENARIOS[cenario]
    ids = [v[0] for v in vertices]
    n = len(ids)
    arestas = []
    ja_conectados = set()

    def _peso():
        return round(rng.uniform(cfg["peso_min"], cfg["peso_max"]), 2)

    for i in range(1, n):
        u = ids[i]
        v = ids[rng.randint(0, i - 1)]
        arestas.append((u, v, _peso()))
        ja_conectados.add(tuple(sorted((u, v))))

    extras = int(0.3 * n)
    tentativas = 0
    while extras > 0 and tentativas < extras * 20:
        tentativas += 1
        u, v = rng.sample(ids, 2)
        chave = tuple(sorted((u, v)))
        if chave in ja_conectados:
            continue
        arestas.append((u, v, _peso()))
        ja_conectados.add(chave)
        extras -= 1

    return arestas


def gerar_cenario(cenario, n, seed=None):
    """
    Gera (vertices, arestas) do cenario com N municipios. A semente padrao
    deriva de (cenario, N), entao cada combinacao produz sempre o mesmo grafo.
    """
    if cenario not in CONFIG_CENARIOS:
        raise ValueError(f"Cenario invalido: {cenario}. Use 'A' ou 'C'.")
    if n < 2:
        raise ValueError("N precisa ser >= 2 para existir ao menos uma aresta.")

    if seed is None:
        seed = (ord(cenario) * 1000) + n
    rng = random.Random(seed)

    vertices = _gerar_vertices(cenario, n, rng)
    arestas = _gerar_arestas(cenario, vertices, rng)
    return vertices, arestas


def construir_grafo(vertices, arestas, direcionado=False):
    """Monta um objeto Grafo a partir de vertices e arestas."""
    g = Grafo(direcionado=direcionado)
    for v in vertices:
        g.adicionar_vertice(v)
    for (u, v, peso) in arestas:
        g.adicionar_aresta(u, v, peso)
    return g


def salvar_json(cenario, n, vertices, arestas):
    """Salva os dados em data/processed/cenario_<X>_n<N>.json."""
    os.makedirs(PASTA_PROCESSED, exist_ok=True)
    caminho = os.path.join(PASTA_PROCESSED, f"cenario_{cenario}_n{n}.json")
    conteudo = {
        "cenario": cenario,
        "descricao": CONFIG_CENARIOS[cenario]["nome_completo"],
        "unidade_peso": CONFIG_CENARIOS[cenario]["unidade_peso"],
        "n_vertices": len(vertices),
        "n_arestas": len(arestas),
        "vertices": [list(v) for v in vertices],
        "arestas": [list(a) for a in arestas],
    }
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(conteudo, f, ensure_ascii=False, indent=2)
    return caminho


def carregar_json(cenario, n):
    """Le um arquivo salvo e devolve (vertices, arestas) como tuplas."""
    caminho = os.path.join(PASTA_PROCESSED, f"cenario_{cenario}_n{n}.json")
    with open(caminho, "r", encoding="utf-8") as f:
        dados = json.load(f)
    vertices = [tuple(v) for v in dados["vertices"]]
    arestas = [tuple(a) for a in dados["arestas"]]
    return vertices, arestas


# Tamanhos exigidos pela Secao 4 do enunciado.
TAMANHOS_PADRAO = [5, 8, 10, 12, 20, 50, 100]


def gerar_todos(salvar=True):
    """Gera (e opcionalmente salva) todos os cenarios em todos os tamanhos."""
    resumo = []
    for cenario in ("A", "C"):
        for n in TAMANHOS_PADRAO:
            vertices, arestas = gerar_cenario(cenario, n)
            if salvar:
                salvar_json(cenario, n, vertices, arestas)
            resumo.append((cenario, n, len(vertices), len(arestas)))
    return resumo


if __name__ == "__main__":
    print("=== Gerando todos os dados sinteticos (Cenarios A e C) ===\n")
    resumo = gerar_todos(salvar=True)
    print(f"{'Cenario':<8}{'N':>5}{'Vertices':>10}{'Arestas':>10}")
    print("-" * 33)
    for (cenario, n, nv, ne) in resumo:
        print(f"{cenario:<8}{n:>5}{nv:>10}{ne:>10}")

    print("\nArquivos salvos em:", PASTA_PROCESSED)

    print("\n=== Previa: Cenario A com N=5 ===")
    vertices, arestas = gerar_cenario("A", 5)
    print("Municipios (id, nome, risco, custo, populacao):")
    for v in vertices:
        print("  ", v)
    print("Rotas (origem, destino, tempo_horas):")
    for a in arestas:
        print("  ", a)

    g = construir_grafo(vertices, arestas)
    print("\nGrafo montado:", g)
    alcancados = g.bfs(vertices[0][0])
    print(f"BFS a partir do hub alcancou {len(alcancados)} de {len(vertices)} "
          f"municipios -> {'CONECTADO' if len(alcancados) == len(vertices) else 'DESCONECTADO'}")
