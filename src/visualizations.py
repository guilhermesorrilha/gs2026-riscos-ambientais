"""
visualizations.py

Gera as figuras obrigatorias do relatorio (Secao 6.1), salvas em report/figuras/:
    grafo_mst_<cenario>.png    grafo de municipios com a MST destacada
    bst_<cenario>.png          diagrama da BST (10-15 nos) por indice de risco
    tempo_vs_n.png             tempo de execucao x N (forca bruta vs Prim)
    explosao_combinatoria.png  arvores avaliadas x N (forca bruta)
    gap_otimalidade.png        gap % entre Prim e o otimo (forca bruta)

networkx + matplotlib desenham os grafos; o backend 'Agg' salva sem abrir janela.
"""

import os
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx

try:
    from data_generator import (gerar_cenario, construir_grafo,
                                 CONFIG_CENARIOS, PASTA_PROCESSED)
    from greedy import prim_mst
    from brute_force import forca_bruta_mst
    from data_structures import BinarySearchTree
except ImportError:
    from src.data_generator import (gerar_cenario, construir_grafo,
                                     CONFIG_CENARIOS, PASTA_PROCESSED)
    from src.greedy import prim_mst
    from src.brute_force import forca_bruta_mst
    from src.data_structures import BinarySearchTree


RAIZ_PROJETO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASTA_FIGURAS = os.path.join(RAIZ_PROJETO, "report", "figuras")


def _garantir_pasta():
    os.makedirs(PASTA_FIGURAS, exist_ok=True)


def figura_grafo_mst(cenario="A", n=12):
    """Desenha o grafo completo em cinza e destaca as arestas da MST (Prim)."""
    _garantir_pasta()
    vertices, arestas = gerar_cenario(cenario, n)
    grafo = construir_grafo(vertices, arestas)
    nomes = {v[0]: v[1] for v in vertices}
    cfg = CONFIG_CENARIOS[cenario]

    G = nx.Graph()
    for (u, v, peso) in arestas:
        G.add_edge(u, v, weight=peso)

    mst = prim_mst(grafo)
    arestas_mst = set()
    for (u, v, _p) in mst["melhor_arvore"]:
        arestas_mst.add(frozenset((u, v)))

    pos = nx.spring_layout(G, seed=42)

    plt.figure(figsize=(9, 7))
    nx.draw_networkx_edges(G, pos, edge_color="lightgray", width=1.0)
    arestas_destaque = [(u, v) for (u, v) in G.edges()
                        if frozenset((u, v)) in arestas_mst]
    nx.draw_networkx_edges(G, pos, edgelist=arestas_destaque,
                           edge_color="crimson", width=2.6)
    hub = vertices[0][0]
    cores = ["gold" if i == hub else "#4C9BE8" for i in G.nodes()]
    nx.draw_networkx_nodes(G, pos, node_color=cores, node_size=520,
                           edgecolors="black")
    nx.draw_networkx_labels(G, pos, labels={i: nomes[i] for i in G.nodes()},
                            font_size=7)
    rotulos = {(u, v): f"{d['weight']:.1f}" for (u, v, d) in G.edges(data=True)
               if frozenset((u, v)) in arestas_mst}
    nx.draw_networkx_edge_labels(G, pos, edge_labels=rotulos, font_size=6)

    plt.title(f"Cenario {cenario} - {cfg['nome_completo']} (N={n})\n"
              f"Arestas em vermelho = MST de cobertura minima "
              f"(custo {mst['melhor_custo']:.1f} {cfg['unidade_peso']})")
    plt.axis("off")
    plt.tight_layout()
    caminho = os.path.join(PASTA_FIGURAS, f"grafo_mst_{cenario}.png")
    plt.savefig(caminho, dpi=150)
    plt.close()
    return caminho


def _posicoes_bst(no, profundidade, contador, posicoes, arestas):
    """Atribui coordenadas aos nos: x = ordem in-order, y = -profundidade."""
    if no is None:
        return
    _posicoes_bst(no.esquerda, profundidade + 1, contador, posicoes, arestas)
    x = contador[0]
    contador[0] += 1
    posicoes[id(no)] = (x, -profundidade)
    if no.esquerda is not None:
        arestas.append((id(no), id(no.esquerda)))
    if no.direita is not None:
        arestas.append((id(no), id(no.direita)))
    _posicoes_bst(no.direita, profundidade + 1, contador, posicoes, arestas)


def figura_bst(cenario="A", n=12):
    """Desenha a BST construida por indice de risco para a instancia dada."""
    _garantir_pasta()
    vertices, _arestas = gerar_cenario(cenario, n)
    arvore = BinarySearchTree()
    for v in vertices:
        arvore.inserir(v)

    posicoes, arestas = {}, []
    _posicoes_bst(arvore.raiz, 0, [0], posicoes, arestas)

    plt.figure(figsize=(11, 6))
    for (pai, filho) in arestas:
        x1, y1 = posicoes[pai]
        x2, y2 = posicoes[filho]
        plt.plot([x1, x2], [y1, y2], color="gray", zorder=1)

    def _desenhar_nos(no):
        if no is None:
            return
        x, y = posicoes[id(no)]
        plt.scatter([x], [y], s=900, color="#9BD18B",
                    edgecolors="black", zorder=2)
        plt.text(x, y, f"{no.municipio[1]}\n{no.chave:.2f}",
                 ha="center", va="center", fontsize=6, zorder=3)
        _desenhar_nos(no.esquerda)
        _desenhar_nos(no.direita)

    _desenhar_nos(arvore.raiz)

    plt.title(f"BST por indice de risco - Cenario {cenario} (N={n})\n"
              f"Altura da arvore = {arvore.altura()} | "
              f"esquerda = menor risco, direita = maior risco")
    plt.axis("off")
    plt.tight_layout()
    caminho = os.path.join(PASTA_FIGURAS, f"bst_{cenario}.png")
    plt.savefig(caminho, dpi=150)
    plt.close()
    return caminho


def _carregar_performance():
    caminho = os.path.join(PASTA_PROCESSED, "performance.json")
    if not os.path.exists(caminho):
        raise FileNotFoundError(
            "Rode antes: py src/performance_monitor.py (gera performance.json)")
    with open(caminho, "r", encoding="utf-8") as f:
        return json.load(f)


def figura_tempo_vs_n(cenario="A"):
    """Curva tempo x N para os dois algoritmos, no mesmo grafico (escala log)."""
    _garantir_pasta()
    dados = [d for d in _carregar_performance() if d["cenario"] == cenario]

    def serie(algoritmo):
        pontos = sorted([(d["n"], d["tempo_ms"]) for d in dados
                         if d["algoritmo"] == algoritmo])
        xs = [p[0] for p in pontos]
        ys = [p[1] for p in pontos]
        return xs, ys

    fb_x, fb_y = serie("forca_bruta")
    pr_x, pr_y = serie("prim")

    plt.figure(figsize=(8, 6))
    plt.plot(fb_x, fb_y, "o-", color="crimson", label="Forca Bruta")
    plt.plot(pr_x, pr_y, "s-", color="seagreen", label="Prim (Guloso)")
    plt.yscale("log")
    plt.xlabel("N (numero de municipios)")
    plt.ylabel("Tempo de execucao (ms) - escala log")
    plt.title(f"Tempo de execucao x N - Cenario {cenario}\n"
              f"Forca Bruta interrompe em N=12; Prim escala ate N=100")
    plt.grid(True, which="both", linestyle="--", alpha=0.4)
    plt.legend()
    plt.tight_layout()
    caminho = os.path.join(PASTA_FIGURAS, "tempo_vs_n.png")
    plt.savefig(caminho, dpi=150)
    plt.close()
    return caminho


def figura_explosao(cenario="A", tamanhos=(5, 8, 10, 12)):
    """Mostra como o numero de arvores avaliadas pela forca bruta dispara com N."""
    _garantir_pasta()
    ns, arvores, chamadas = [], [], []
    for n in tamanhos:
        vertices, arestas = gerar_cenario(cenario, n)
        grafo = construir_grafo(vertices, arestas)
        r = forca_bruta_mst(grafo)
        ns.append(n)
        arvores.append(r["num_arvores"])
        chamadas.append(r["num_chamadas"])

    plt.figure(figsize=(8, 6))
    plt.plot(ns, chamadas, "o-", color="darkorange",
             label="Chamadas recursivas")
    plt.plot(ns, arvores, "s-", color="purple",
             label="Arvores geradoras avaliadas")
    plt.yscale("log")
    plt.xlabel("N (numero de municipios)")
    plt.ylabel("Quantidade (escala log)")
    plt.title(f"Explosao combinatoria da Forca Bruta - Cenario {cenario}\n"
              f"O esforco cresce muito mais rapido que N")
    plt.grid(True, which="both", linestyle="--", alpha=0.4)
    plt.legend()
    plt.tight_layout()
    caminho = os.path.join(PASTA_FIGURAS, "explosao_combinatoria.png")
    plt.savefig(caminho, dpi=150)
    plt.close()
    return caminho


def figura_gap(cenario="A", tamanhos=(5, 8, 10, 12)):
    """Diferenca percentual entre o custo do Prim e o otimo da forca bruta."""
    _garantir_pasta()
    ns, gaps = [], []
    for n in tamanhos:
        vertices, arestas = gerar_cenario(cenario, n)
        grafo = construir_grafo(vertices, arestas)
        otimo = forca_bruta_mst(grafo)["melhor_custo"]
        guloso = prim_mst(grafo)["melhor_custo"]
        gap = 0.0 if otimo == 0 else (guloso - otimo) / otimo * 100
        ns.append(n)
        gaps.append(gap)

    plt.figure(figsize=(8, 6))
    plt.plot(ns, gaps, "o-", color="navy")
    plt.axhline(0, color="gray", linestyle="--", alpha=0.6)
    plt.ylim(-1, 1)
    plt.xlabel("N (numero de municipios)")
    plt.ylabel("Gap de otimalidade (%)")
    plt.title(f"Gap entre Prim e o otimo (Forca Bruta) - Cenario {cenario}\n"
              f"Gap ~ 0% confirma que o Prim e otimo para a MST")
    plt.grid(True, linestyle="--", alpha=0.4)
    plt.tight_layout()
    caminho = os.path.join(PASTA_FIGURAS, "gap_otimalidade.png")
    plt.savefig(caminho, dpi=150)
    plt.close()
    return caminho


def gerar_todas():
    caminhos = []
    caminhos.append(figura_grafo_mst("A", 12))
    caminhos.append(figura_grafo_mst("C", 12))
    caminhos.append(figura_bst("A", 12))
    caminhos.append(figura_tempo_vs_n("A"))
    caminhos.append(figura_explosao("A"))
    caminhos.append(figura_gap("A"))
    return caminhos


if __name__ == "__main__":
    print("=== Gerando figuras obrigatorias ===\n")
    for caminho in gerar_todas():
        print("  salvo:", caminho)
    print("\nFiguras prontas em:", PASTA_FIGURAS)
