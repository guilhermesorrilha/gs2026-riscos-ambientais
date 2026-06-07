"""
performance_monitor.py

Monitoramento de desempenho (Secao 4). Para cada algoritmo e cada N (5, 8, 10,
12, 20, 50, 100) registra tempo (time.perf_counter, em ms), memoria
(tracemalloc, em MB) e numero de operacoes elementares (chamadas recursivas na
forca bruta; insercoes no heap no Prim).

Tempo e memoria sao medidos em execucoes separadas: o tracemalloc deixa o
programa mais lento, entao mediria o tempo de forma poluida. A forca bruta so
roda ate N=12 (acima disso e inviavel); o Prim roda em todos os tamanhos.
"""

import os
import json
import tracemalloc
from time import perf_counter

try:
    from data_generator import (gerar_cenario, construir_grafo,
                                 TAMANHOS_PADRAO, PASTA_PROCESSED)
    from brute_force import forca_bruta_mst
    from greedy import prim_mst
except ImportError:
    from src.data_generator import (gerar_cenario, construir_grafo,
                                     TAMANHOS_PADRAO, PASTA_PROCESSED)
    from src.brute_force import forca_bruta_mst
    from src.greedy import prim_mst


LIMITE_FORCA_BRUTA = 12


def medir_tempo_ms(funcao, grafo, repeticoes=5):
    """Roda 'funcao(grafo)' varias vezes e devolve (menor tempo em ms, resultado)."""
    menor = float("inf")
    resultado = None
    for _ in range(repeticoes):
        inicio = perf_counter()
        resultado = funcao(grafo)
        fim = perf_counter()
        decorrido = (fim - inicio) * 1000.0
        if decorrido < menor:
            menor = decorrido
    return menor, resultado


def medir_memoria_mb(funcao, grafo):
    """Pico de memoria de 'funcao(grafo)', em MB, medido com tracemalloc."""
    tracemalloc.start()
    funcao(grafo)
    _atual, pico = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return pico / (1024 * 1024)


def _operacoes(nome_algoritmo, resultado):
    if nome_algoritmo == "forca_bruta":
        return resultado["num_chamadas"]
    return resultado["num_insercoes_heap"]


def benchmark_cenario(cenario, tamanhos=None, repeticoes=5):
    """Roda Prim (todos os N) e forca bruta (ate N=12); retorna uma linha por (algoritmo, N)."""
    if tamanhos is None:
        tamanhos = TAMANHOS_PADRAO

    linhas = []
    for n in tamanhos:
        vertices, arestas = gerar_cenario(cenario, n)
        grafo = construir_grafo(vertices, arestas)

        tempo, res = medir_tempo_ms(prim_mst, grafo, repeticoes)
        memoria = medir_memoria_mb(prim_mst, grafo)
        linhas.append({
            "cenario": cenario, "algoritmo": "prim", "n": n,
            "tempo_ms": tempo, "memoria_mb": memoria,
            "operacoes": _operacoes("prim", res),
            "custo": res["melhor_custo"],
        })

        if n <= LIMITE_FORCA_BRUTA:
            tempo, res = medir_tempo_ms(forca_bruta_mst, grafo, repeticoes)
            memoria = medir_memoria_mb(forca_bruta_mst, grafo)
            linhas.append({
                "cenario": cenario, "algoritmo": "forca_bruta", "n": n,
                "tempo_ms": tempo, "memoria_mb": memoria,
                "operacoes": _operacoes("forca_bruta", res),
                "custo": res["melhor_custo"],
            })

    return linhas


def salvar_resultados(linhas, nome_arquivo="performance.json"):
    """Salva as medicoes em data/processed/ para uso nas visualizacoes."""
    os.makedirs(PASTA_PROCESSED, exist_ok=True)
    caminho = os.path.join(PASTA_PROCESSED, nome_arquivo)
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(linhas, f, ensure_ascii=False, indent=2)
    return caminho


if __name__ == "__main__":
    todas_linhas = []
    for cenario in ("A", "C"):
        print(f"\n=== Monitoramento de Desempenho - Cenario {cenario} ===")
        print(f"{'algoritmo':<13}{'N':>5}{'tempo (ms)':>14}"
              f"{'memoria (MB)':>15}{'operacoes':>12}")
        print("-" * 59)
        linhas = benchmark_cenario(cenario)
        todas_linhas.extend(linhas)
        for l in sorted(linhas, key=lambda x: (x["n"], x["algoritmo"])):
            print(f"{l['algoritmo']:<13}{l['n']:>5}{l['tempo_ms']:>14.4f}"
                  f"{l['memoria_mb']:>15.5f}{l['operacoes']:>12}")

    caminho = salvar_resultados(todas_linhas)
    print(f"\nResultados salvos em: {caminho}")
