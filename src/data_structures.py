"""
data_structures.py

Estruturas centrais do projeto, implementadas sem bibliotecas externas:
    1) Grafo ponderado (dicionario de listas de adjacencia) para os municipios.
    2) BST (Node + BinarySearchTree) que organiza os municipios por indice de risco.

Cada municipio (vertice) e a tupla:
    (id_municipio, nome, indice_risco, custo_atendimento, populacao)
"""

from collections import deque


class Grafo:
    """
    Grafo ponderado como dicionario de listas de adjacencia:
        adjacencia = {id_vertice: [(vizinho, peso), ...]}
        vertices   = {id_vertice: (id, nome, risco, custo, populacao)}

    Usamos lista de adjacencia (e nao matriz) por ser uma rede esparsa:
    gasta O(V + E) de memoria contra O(V^2) da matriz.
    """

    def __init__(self, direcionado=False):
        self.adjacencia = {}
        self.vertices = {}
        self.direcionado = direcionado

    def adicionar_vertice(self, vertice):
        id_municipio = vertice[0]
        self.vertices[id_municipio] = vertice
        if id_municipio not in self.adjacencia:
            self.adjacencia[id_municipio] = []

    def adicionar_aresta(self, u, v, peso):
        self.adjacencia[u].append((v, peso))
        if not self.direcionado:
            self.adjacencia[v].append((u, peso))

    def vizinhos(self, u):
        return self.adjacencia.get(u, [])

    def numero_de_vertices(self):
        return len(self.vertices)

    def numero_de_arestas(self):
        total = sum(len(lista) for lista in self.adjacencia.values())
        return total if self.direcionado else total // 2

    def lista_arestas(self):
        """Todas as arestas como (u, v, peso), sem duplicar em grafo nao-direcionado."""
        arestas = []
        vistas = set()
        for u in self.adjacencia:
            for (v, peso) in self.adjacencia[u]:
                chave = (u, v) if self.direcionado else tuple(sorted((u, v)))
                if chave not in vistas:
                    vistas.add(chave)
                    arestas.append((u, v, peso))
        return arestas

    def bfs(self, origem):
        """Busca em largura a partir de 'origem'; retorna a ordem de visita."""
        visitados = set([origem])
        fila = deque([origem])
        ordem_visita = []
        while fila:
            atual = fila.popleft()
            ordem_visita.append(atual)
            for (vizinho, _peso) in self.vizinhos(atual):
                if vizinho not in visitados:
                    visitados.add(vizinho)
                    fila.append(vizinho)
        return ordem_visita

    def __repr__(self):
        return (f"Grafo(direcionado={self.direcionado}, "
                f"V={self.numero_de_vertices()}, E={self.numero_de_arestas()})")


class Node:
    """No da BST. Guarda a tupla do municipio e usa o indice_risco como chave."""

    def __init__(self, municipio):
        self.municipio = municipio
        self.chave = municipio[2]          # indice_risco
        self.esquerda = None
        self.direita = None


class BinarySearchTree:
    """
    BST sobre o indice de risco dos municipios (esquerda < pai <= direita).
    Operacoes: inserir, buscar(r_min, r_max), percurso_in_order, altura, remover.
    """

    def __init__(self):
        self.raiz = None
        self.tamanho = 0

    def inserir(self, municipio):
        self.raiz = self._inserir(self.raiz, municipio)
        self.tamanho += 1

    def _inserir(self, no, municipio):
        if no is None:
            return Node(municipio)
        if municipio[2] < no.chave:
            no.esquerda = self._inserir(no.esquerda, municipio)
        else:
            no.direita = self._inserir(no.direita, municipio)
        return no

    def buscar(self, r_min, r_max):
        """Municipios com risco em [r_min, r_max], podando ramos fora da faixa."""
        resultado = []
        self._buscar(self.raiz, r_min, r_max, resultado)
        return resultado

    def _buscar(self, no, r_min, r_max, resultado):
        if no is None:
            return
        if no.chave > r_min:
            self._buscar(no.esquerda, r_min, r_max, resultado)
        if r_min <= no.chave <= r_max:
            resultado.append(no.municipio)
        if no.chave < r_max:
            self._buscar(no.direita, r_min, r_max, resultado)

    def percurso_in_order(self):
        """Municipios em ordem crescente de risco (esquerda -> raiz -> direita)."""
        resultado = []
        self._in_order(self.raiz, resultado)
        return resultado

    def _in_order(self, no, resultado):
        if no is None:
            return
        self._in_order(no.esquerda, resultado)
        resultado.append(no.municipio)
        self._in_order(no.direita, resultado)

    def altura(self):
        """Numero de niveis da arvore (arvore vazia tem altura 0)."""
        return self._altura(self.raiz)

    def _altura(self, no):
        if no is None:
            return 0
        return 1 + max(self._altura(no.esquerda), self._altura(no.direita))

    def remover(self, id_municipio):
        # A arvore e ordenada por risco; primeiro achamos a chave (risco) do id.
        chave = self._achar_chave_por_id(self.raiz, id_municipio)
        if chave is None:
            return
        self.raiz = self._remover(self.raiz, chave, id_municipio)
        self.tamanho -= 1

    def _achar_chave_por_id(self, no, id_municipio):
        if no is None:
            return None
        if no.municipio[0] == id_municipio:
            return no.chave
        esquerda = self._achar_chave_por_id(no.esquerda, id_municipio)
        if esquerda is not None:
            return esquerda
        return self._achar_chave_por_id(no.direita, id_municipio)

    def _remover(self, no, chave, id_municipio):
        if no is None:
            return None
        if chave < no.chave:
            no.esquerda = self._remover(no.esquerda, chave, id_municipio)
        elif chave > no.chave:
            no.direita = self._remover(no.direita, chave, id_municipio)
        else:
            # Riscos iguais com ids diferentes: segue procurando o id certo.
            if no.municipio[0] != id_municipio:
                no.direita = self._remover(no.direita, chave, id_municipio)
                return no
            if no.esquerda is None:
                return no.direita
            if no.direita is None:
                return no.esquerda
            # No com dois filhos: substitui pelo sucessor (menor da subarvore direita).
            sucessor = self._minimo(no.direita)
            no.municipio = sucessor.municipio
            no.chave = sucessor.chave
            no.direita = self._remover(no.direita, sucessor.chave,
                                       sucessor.municipio[0])
        return no

    def _minimo(self, no):
        atual = no
        while atual.esquerda is not None:
            atual = atual.esquerda
        return atual


if __name__ == "__main__":
    print("=== Teste do Grafo ===")
    g = Grafo(direcionado=False)
    municipios = [
        (4314902, "Porto Alegre", 0.72, 1850.0, 1400000),
        (4300406, "Canoas",       0.65, 1200.0, 350000),
        (4316808, "Novo Hamburgo",0.40, 900.0,  240000),
        (4307005, "Caxias do Sul",0.30, 1500.0, 510000),
    ]
    for m in municipios:
        g.adicionar_vertice(m)
    g.adicionar_aresta(4314902, 4300406, 2.5)
    g.adicionar_aresta(4314902, 4316808, 1.8)
    g.adicionar_aresta(4300406, 4307005, 3.1)
    print(g)
    print("Vizinhos de Porto Alegre:", g.vizinhos(4314902))
    print("Ordem do BFS a partir de Porto Alegre:", g.bfs(4314902))

    print("\n=== Teste da BST (por indice de risco) ===")
    arvore = BinarySearchTree()
    for m in municipios:
        arvore.inserir(m)
    print("Altura da arvore:", arvore.altura())
    print("Municipios em ordem crescente de risco:")
    for m in arvore.percurso_in_order():
        print(f"   risco {m[2]:.2f} -> {m[1]}")
    print("Municipios com risco entre 0.50 e 0.80:")
    for m in arvore.buscar(0.50, 0.80):
        print(f"   risco {m[2]:.2f} -> {m[1]}")
