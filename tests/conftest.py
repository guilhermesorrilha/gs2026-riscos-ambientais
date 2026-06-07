"""
conftest.py
===========
Arquivo de apoio do pytest. Sua unica funcao aqui e adicionar a pasta 'src'
ao caminho de importacao (sys.path), para que os testes consigam fazer
'import data_structures', 'import greedy', etc., sem precisar instalar nada.
O pytest carrega este arquivo automaticamente antes de rodar os testes.
"""

import os
import sys

# Sobe um nivel (de tests/ para a raiz) e entra em src/.
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(RAIZ, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)
