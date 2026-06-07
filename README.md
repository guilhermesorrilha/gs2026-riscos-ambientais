# Monitoramento de Riscos Ambientais com Árvores, Grafos e Algoritmos

**FIAP — Global Solution 2026 · 1º Semestre · Dynamic Programming**
Disciplina: Estruturas de Dados e Algoritmos — Prof. André Marques

Sistema em Python para monitoramento e triagem de riscos ambientais em
municípios brasileiros, usando um grafo ponderado de municípios, uma Árvore
Binária de Busca (BST) por índice de risco, e a comparação entre um algoritmo
de Força Bruta (busca exaustiva) e um algoritmo Guloso (Prim / MST).

## Integrantes do grupo

| Nome | RM |
|------|----|
| Guilherme de Melo Sorrilha | 563825 |
| Nicolas Barnabe da Cruz | 561997 |
| Luiz Antônio Moraes Santos | 562142 |
| Kevin Carvalho Venâncio | 561459 |
| Yan Breno | 566412 |

## Cenários escolhidos

O projeto foi instanciado em dois dos cenários brasileiros do enunciado:

- **Cenário A — Rede de resposta a enchentes no Rio Grande do Sul.**
  Vértices = municípios; arestas = rodovias; peso = tempo de deslocamento
  (horas). Objetivo: encontrar a MST de cobertura mínima para posicionar
  equipes de resposta a partir de Porto Alegre (o *hub*).

- **Cenário C — Cobertura de conectividade rural via satélite.**
  Vértices = municípios sem banda larga; peso = custo estimado de instalação
  da estação (R$ mil). Objetivo: a MST que conecta todos os municípios ao
  *backbone* de internet com o menor custo total.

### Sobre os dados (sintéticos)

Conforme a Seção 5 do enunciado, usamos dados sintéticos devidamente
justificados, gerados por `src/data_generator.py`. A escolha garante:
(1) reprodutibilidade (semente fixa → sempre o mesmo grafo);
(2) controle exato do tamanho N exigido pela Seção 4 (5, 8, 10, 12, 20, 50,
100); (3) foco do trabalho nas estruturas de dados e algoritmos, e não na
limpeza de bases externas. A estrutura dos dados imita os dados reais descritos
nos cenários (tuplas de município, grafo esparso e conectado).

## Estrutura do repositório

```
gs2026-riscos-ambientais/
├── README.md                      Este arquivo
├── requirements.txt               Dependências Python
├── data/
│   ├── raw/                       Dados brutos (reservado)
│   └── processed/                 Grafos gerados (JSON) + performance.json
├── src/
│   ├── data_structures.py        Grafo (lista de adjacência + BFS) e BST
│   ├── data_generator.py         Geração dos dados sintéticos (Cenários A e C)
│   ├── brute_force.py            Força Bruta — enumera todas as MSTs (gabarito)
│   ├── greedy.py                 Algoritmo Guloso de Prim (MST) + uso da BST
│   ├── performance_monitor.py    Tempo (perf_counter), memória (tracemalloc)
│   └── visualizations.py         Geração das figuras obrigatórias
├── notebooks/
│   └── analise_resultados.ipynb  Análise interativa e escala de decisão
├── tests/
│   ├── conftest.py               Configuração de import dos testes
│   └── test_algorithms.py        Testes unitários (pytest)
└── report/
    ├── figuras/                  Figuras geradas (PNG)
    └── relatorio_final.pdf       Relatório técnico (PDF)
```

## Descrição dos módulos

| Módulo | O que faz |
|--------|-----------|
| `data_structures.py` | Implementa do zero o `Grafo` (dicionário de listas de adjacência, com BFS) e a BST (`Node` + `BinarySearchTree`: `inserir`, `buscar` por faixa, `percurso_in_order`, `altura`, `remover`). |
| `data_generator.py` | Gera grafos sintéticos conectados de qualquer tamanho para os Cenários A e C. Garante conectividade com uma árvore geradora aleatória + arestas extras. Salva/lê em JSON. |
| `brute_force.py` | Força Bruta com recursão e *backtracking*: enumera todas as árvores geradoras (detecta ciclos com Union-Find), acha a de menor custo (ótimo global) e conta chamadas recursivas e árvores avaliadas. |
| `greedy.py` | Algoritmo de Prim (Guloso) com fila de prioridade `heapq`. Constrói a MST, mantém dicionários de custo acumulado e predecessor, conta inserções no heap e usa a BST para listar municípios de alto risco a priorizar. |
| `performance_monitor.py` | Mede tempo (`time.perf_counter`), memória (`tracemalloc`) e operações para cada N. A Força Bruta roda até N=12; o Prim até N=100. |
| `visualizations.py` | Gera as figuras obrigatórias (grafo+MST, diagrama da BST, tempo×N, explosão combinatória, gap de otimalidade). |

## Como executar

Pré-requisito: Python 3.x. Nos exemplos abaixo usamos o comando `py`
(Windows). Em Linux/Mac, troque por `python3`.

1. Instalar as dependências:
```bash
py -m pip install -r requirements.txt
```

2. Testar as estruturas de dados (Grafo e BST):
```bash
py src/data_structures.py
```

3. Gerar os dados sintéticos (Cenários A e C, todos os tamanhos):
```bash
py src/data_generator.py
```

4. Rodar a Força Bruta (gabarito) e o Prim (Guloso):
```bash
py src/brute_force.py
py src/greedy.py
```

5. Medir desempenho (gera `data/processed/performance.json`):
```bash
py src/performance_monitor.py
```

6. Gerar todas as figuras (em `report/figuras/`):
```bash
py src/visualizations.py
```

7. Rodar os testes automatizados:
```bash
py -m pytest -v
```

## Principais resultados

- O Prim encontra a MST com custo idêntico ao ótimo da Força Bruta (gap = 0%)
  em todos os tamanhos testados — confirmando, na prática, que o Guloso é ótimo
  para o problema da MST.
- A Força Bruta sofre explosão combinatória e torna-se inviável a partir de
  N ≈ 12, enquanto o Prim escala suavemente até N = 100.
- Suíte de testes automatizados (pytest) valida estruturas e algoritmos.

## Conexão com os ODS da ONU

O projeto alinha-se aos ODS 2 (Fome Zero / agricultura), 9 (Indústria, Inovação
e Infraestrutura), 11 (Cidades e Comunidades Sustentáveis) e 13 (Ação contra a
Mudança Global do Clima), ao apoiar decisões de resposta a desastres e de
inclusão digital rural.
