"""
brute_force.py

Forca bruta para a Arvore Geradora Minima (MST). Enumera todas as arvores
geradoras do grafo via recursao com backtracking; o menor custo encontrado e o
otimo global, usado como gabarito para validar o Guloso (Prim).

A cada aresta abrimos dois ramos: incluir (se nao fechar ciclo) ou nao incluir.
Ciclos sao detectados com Union-Find simples, sem compressao de caminho, para
que a uniao possa ser desfeita no backtracking. Os contadores de chamadas
recursivas e de arvores avaliadas evidenciam a explosao combinatoria.
"""

try:
    from data_structures import Grafo
    from data_generator import gerar_cenario, construir_grafo
except ImportError:
    from src.data_structures import Grafo
    from src.data_generator import gerar_cenario, construir_grafo


def _encontrar(pai, x):
    """Representante (raiz) do grupo de x no Union-Find."""
    while pai[x] != x:
        x = pai[x]
    return x


def forca_bruta_mst(grafo):
    """
    Enumera todas as arvores geradoras e devolve a de menor custo.

    Retorna dict com: melhor_custo, melhor_arvore (lista de (u,v,peso)),
    num_arvores (arvores avaliadas) e num_chamadas (chamadas recursivas).
    """
    arestas = grafo.lista_arestas()
    ids = list(grafo.vertices.keys())
    V = len(ids)
    alvo = V - 1                             # arestas de uma arvore geradora

    pai = {i: i for i in ids}
    contadores = {"arvores": 0, "chamadas": 0}
    melhor = {"custo": None, "arvore": None}

    def _backtrack(indice, escolhidas, custo_atual, qtd):
        contadores["chamadas"] += 1

        if qtd == alvo:                      # arvore geradora completa
            contadores["arvores"] += 1
            if melhor["custo"] is None or custo_atual < melhor["custo"]:
                melhor["custo"] = custo_atual
                melhor["arvore"] = list(escolhidas)
            return

        if indice >= len(arestas):
            return
        # Poda: se nem todas as arestas restantes completam a arvore, desiste.
        restantes = len(arestas) - indice
        if qtd + restantes < alvo:
            return

        u, v, peso = arestas[indice]

        # Ramo 1: incluir a aresta, se nao fechar ciclo.
        ru, rv = _encontrar(pai, u), _encontrar(pai, v)
        if ru != rv:
            pai[rv] = ru
            escolhidas.append((u, v, peso))
            _backtrack(indice + 1, escolhidas, custo_atual + peso, qtd + 1)
            escolhidas.pop()
            pai[rv] = rv                     # desfaz a uniao

        # Ramo 2: nao incluir a aresta.
        _backtrack(indice + 1, escolhidas, custo_atual, qtd)

    _backtrack(0, [], 0.0, 0)

    return {
        "melhor_custo": melhor["custo"],
        "melhor_arvore": melhor["arvore"],
        "num_arvores": contadores["arvores"],
        "num_chamadas": contadores["chamadas"],
    }


if __name__ == "__main__":
    print("=== Forca Bruta: MST do Cenario A com N=5 ===\n")
    vertices, arestas = gerar_cenario("A", 5)
    g = construir_grafo(vertices, arestas)
    nomes = {v[0]: v[1] for v in vertices}

    resultado = forca_bruta_mst(g)
    print(f"Custo total da MST otima: {resultado['melhor_custo']:.2f} horas")
    print("Arestas escolhidas (rota -> tempo):")
    for (u, v, peso) in resultado["melhor_arvore"]:
        print(f"   {nomes[u]:>12} <-> {nomes[v]:<12} {peso:>5.2f} h")
    print(f"\nArvores geradoras avaliadas: {resultado['num_arvores']}")
    print(f"Chamadas recursivas........: {resultado['num_chamadas']}")

    print("\n=== Explosao combinatoria: arvores avaliadas conforme N cresce ===")
    print(f"{'N':>4}{'arestas':>10}{'arvores':>12}{'chamadas':>12}")
    print("-" * 38)
    for n in (5, 8, 10, 12):
        vts, ars = gerar_cenario("A", n)
        gg = construir_grafo(vts, ars)
        r = forca_bruta_mst(gg)
        print(f"{n:>4}{gg.numero_de_arestas():>10}{r['num_arvores']:>12}{r['num_chamadas']:>12}")
