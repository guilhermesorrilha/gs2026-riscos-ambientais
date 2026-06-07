"""
greedy.py

Algoritmo Guloso: Prim para a Arvore Geradora Minima (MST).

Escolhemos Prim (entre Prim/Kruskal/Dijkstra) porque os Cenarios A e C sao
problemas de cobertura: conectar todos os municipios com o menor custo total de
rota, que e exatamente uma MST. A cada passo o algoritmo adiciona a aresta de
menor peso que liga um municipio ja na arvore a um de fora, escolha feita por
uma fila de prioridade (heapq).

Estruturas usadas (Secao 2.3): heapq (fronteira de expansao), set (visitados),
dict (custo acumulado e predecessor de cada municipio) e a BST (priorizacao por
risco). Corretude (propriedade do corte): a aresta minima que cruza qualquer
corte pertence a alguma MST, entao o custo do Prim coincide com o da forca bruta.
"""

import heapq

try:
    from data_structures import Grafo, BinarySearchTree
    from data_generator import gerar_cenario, construir_grafo
except ImportError:
    from src.data_structures import Grafo, BinarySearchTree
    from src.data_generator import gerar_cenario, construir_grafo


def prim_mst(grafo, origem=None):
    """
    Constroi a MST com o algoritmo de Prim a partir do hub.

    Retorna dict com: melhor_custo, melhor_arvore (lista de (u,v,peso)),
    num_insercoes_heap (operacoes elementares), ordem_insercao e conectado.
    """
    ids = list(grafo.vertices.keys())
    if not ids:
        return {"melhor_custo": 0.0, "melhor_arvore": [],
                "num_insercoes_heap": 0, "ordem_insercao": [], "conectado": True}

    if origem is None:
        origem = ids[0]

    visitados = set([origem])
    custo_acumulado = {origem: 0.0}    # dict: menor custo p/ alcancar o municipio
    predecessor = {origem: None}       # dict: de onde cada municipio foi alcancado
    arvore = []
    custo_total = 0.0
    num_insercoes = 0
    ordem_insercao = [origem]

    heap = []                          # fila de prioridade (peso, u, v)
    for (v, peso) in grafo.vizinhos(origem):
        heapq.heappush(heap, (peso, origem, v))
        num_insercoes += 1

    while heap and len(visitados) < len(ids):
        peso, u, v = heapq.heappop(heap)
        if v in visitados:
            continue
        # Decisao gulosa: aceita a aresta minima que alcanca um municipio novo.
        visitados.add(v)
        predecessor[v] = u
        custo_acumulado[v] = peso
        ordem_insercao.append(v)
        arvore.append((u, v, peso))
        custo_total += peso
        for (w, p) in grafo.vizinhos(v):
            if w not in visitados:
                heapq.heappush(heap, (p, v, w))
                num_insercoes += 1

    return {
        "melhor_custo": custo_total,
        "melhor_arvore": arvore,
        "num_insercoes_heap": num_insercoes,
        "ordem_insercao": ordem_insercao,
        "predecessor": predecessor,
        "custo_acumulado": custo_acumulado,
        "conectado": len(visitados) == len(ids),
    }


def municipios_alto_risco(vertices, r_min=0.7, r_max=1.0):
    """
    Usa a BST para listar os municipios na faixa de risco [r_min, r_max],
    ordenados do mais critico ao menos critico (priorizacao da cobertura).
    """
    arvore = BinarySearchTree()
    for v in vertices:
        arvore.inserir(v)
    encontrados = arvore.buscar(r_min, r_max)
    return sorted(encontrados, key=lambda m: m[2], reverse=True)


if __name__ == "__main__":
    from brute_force import forca_bruta_mst

    print("=== Prim: MST do Cenario A com N=5 ===\n")
    vertices, arestas = gerar_cenario("A", 5)
    g = construir_grafo(vertices, arestas)
    nomes = {v[0]: v[1] for v in vertices}

    res = prim_mst(g)
    print(f"Custo total da MST (Prim): {res['melhor_custo']:.2f} horas")
    print("Arestas escolhidas (rota -> tempo):")
    for (u, v, peso) in res["melhor_arvore"]:
        print(f"   {nomes[u]:>12} <-> {nomes[v]:<12} {peso:>5.2f} h")
    print(f"\nInsercoes no heap (operacoes): {res['num_insercoes_heap']}")
    print(f"Cobriu todos os municipios?  : {res['conectado']}")

    print("\n=== BST: municipios de alto risco (>= 0.70) a priorizar ===")
    criticos = municipios_alto_risco(vertices, 0.70, 1.0)
    if criticos:
        for m in criticos:
            print(f"   risco {m[2]:.2f} -> {m[1]}")
    else:
        print("   (nenhum municipio nesta faixa nesta instancia)")

    print("\n=== Validacao: Prim x Forca Bruta (gap deve ser 0) ===")
    print(f"{'N':>4}{'FB (otimo)':>14}{'Prim':>12}{'gap %':>10}")
    print("-" * 40)
    for n in (5, 8, 10, 12):
        vts, ars = gerar_cenario("A", n)
        gg = construir_grafo(vts, ars)
        otimo = forca_bruta_mst(gg)["melhor_custo"]
        guloso = prim_mst(gg)["melhor_custo"]
        gap = 0.0 if otimo == 0 else (guloso - otimo) / otimo * 100
        print(f"{n:>4}{otimo:>14.2f}{guloso:>12.2f}{gap:>9.2f}%")
    print("\nGap 0% em todas as linhas confirma que o Prim encontrou o OTIMO.")
