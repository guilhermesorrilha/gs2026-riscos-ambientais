"""
test_algorithms.py
==================
Testes automatizados (pytest) das estruturas e algoritmos do projeto.

Cobrem:
    - Grafo:       conectividade (BFS) e contagem de arestas;
    - BST:         insercao/ordenacao, busca por faixa, altura e remocao;
    - Forca Bruta: a arvore tem N-1 arestas e o custo e o otimo;
    - Prim:        cobre todos os vertices e seu custo COINCIDE com a Forca
                   Bruta (gap = 0) para varios tamanhos e os dois cenarios.

Rode com:  py -m pytest -v
"""

import math
import pytest

from data_generator import gerar_cenario, construir_grafo
from data_structures import BinarySearchTree
from brute_force import forca_bruta_mst
from greedy import prim_mst


# Tamanhos pequenos onde a Forca Bruta ainda e viavel (serve de gabarito).
TAMANHOS_PEQUENOS = [5, 8, 10, 12]
CENARIOS = ["A", "C"]


# ===========================================================================
#  Testes do GRAFO
# ===========================================================================
@pytest.mark.parametrize("cenario", CENARIOS)
@pytest.mark.parametrize("n", [5, 12, 50])
def test_grafo_conectado(cenario, n):
    """O BFS partindo do hub deve alcancar TODOS os municipios."""
    vertices, arestas = gerar_cenario(cenario, n)
    g = construir_grafo(vertices, arestas)
    alcancados = g.bfs(vertices[0][0])
    assert len(alcancados) == n


@pytest.mark.parametrize("n", [5, 8, 12, 20])
def test_grafo_contagem_arestas(n):
    """Numero de arestas = (N-1 da arvore base) + ~30% de extras."""
    vertices, arestas = gerar_cenario("A", n)
    g = construir_grafo(vertices, arestas)
    esperado = (n - 1) + int(0.3 * n)
    assert g.numero_de_arestas() == esperado


# ===========================================================================
#  Testes da BST
# ===========================================================================
def _montar_bst(cenario="A", n=12):
    vertices, _ = gerar_cenario(cenario, n)
    arvore = BinarySearchTree()
    for v in vertices:
        arvore.inserir(v)
    return arvore, vertices


def test_bst_in_order_ordenado():
    """O percurso in-order deve sair em ordem CRESCENTE de risco."""
    arvore, _ = _montar_bst("A", 12)
    riscos = [m[2] for m in arvore.percurso_in_order()]
    assert riscos == sorted(riscos)


def test_bst_busca_faixa():
    """A busca por faixa retorna exatamente os municipios no intervalo."""
    arvore, vertices = _montar_bst("A", 20)
    r_min, r_max = 0.4, 0.7
    encontrados = arvore.buscar(r_min, r_max)
    # Confere contra um filtro manual sobre a lista original.
    esperados = [m for m in vertices if r_min <= m[2] <= r_max]
    assert sorted(encontrados) == sorted(esperados)


def test_bst_altura_coerente():
    """A altura fica entre log2(N) (perfeita) e N (degenerada)."""
    arvore, _ = _montar_bst("A", 12)
    altura = arvore.altura()
    assert 1 <= altura <= 12


def test_bst_remover():
    """Apos remover um municipio, ele some e o tamanho diminui em 1."""
    arvore, vertices = _montar_bst("A", 10)
    alvo = vertices[3]                 # um municipio qualquer
    tamanho_antes = arvore.tamanho
    arvore.remover(alvo[0])
    ids_restantes = [m[0] for m in arvore.percurso_in_order()]
    assert alvo[0] not in ids_restantes
    assert arvore.tamanho == tamanho_antes - 1
    # A ordenacao deve continuar valida apos a remocao.
    riscos = [m[2] for m in arvore.percurso_in_order()]
    assert riscos == sorted(riscos)


# ===========================================================================
#  Testes da FORCA BRUTA
# ===========================================================================
@pytest.mark.parametrize("cenario", CENARIOS)
@pytest.mark.parametrize("n", TAMANHOS_PEQUENOS)
def test_forca_bruta_numero_de_arestas(cenario, n):
    """Uma arvore geradora de N vertices tem exatamente N-1 arestas."""
    vertices, arestas = gerar_cenario(cenario, n)
    g = construir_grafo(vertices, arestas)
    resultado = forca_bruta_mst(g)
    assert len(resultado["melhor_arvore"]) == n - 1


# ===========================================================================
#  Testes do PRIM (Guloso)
# ===========================================================================
@pytest.mark.parametrize("cenario", CENARIOS)
@pytest.mark.parametrize("n", [5, 12, 50, 100])
def test_prim_cobre_todos(cenario, n):
    """A MST do Prim deve conectar todos os municipios (N-1 arestas)."""
    vertices, arestas = gerar_cenario(cenario, n)
    g = construir_grafo(vertices, arestas)
    resultado = prim_mst(g)
    assert resultado["conectado"] is True
    assert len(resultado["melhor_arvore"]) == n - 1


# ===========================================================================
#  Teste-CHAVE: Prim deve coincidir com o otimo da Forca Bruta (gap = 0)
# ===========================================================================
@pytest.mark.parametrize("cenario", CENARIOS)
@pytest.mark.parametrize("n", TAMANHOS_PEQUENOS)
def test_prim_e_otimo(cenario, n):
    """
    O custo do Prim deve ser IGUAL ao otimo da Forca Bruta.
    Usamos math.isclose (tolerancia) por causa de arredondamentos de float.
    """
    vertices, arestas = gerar_cenario(cenario, n)
    g = construir_grafo(vertices, arestas)
    otimo = forca_bruta_mst(g)["melhor_custo"]
    guloso = prim_mst(g)["melhor_custo"]
    assert math.isclose(guloso, otimo, rel_tol=1e-9, abs_tol=1e-9)
