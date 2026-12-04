"""Geradores de grafos para os cenários de benchmark (Etapa 3)."""
import random

from src.grafo import Grafo


def grafo_aleatorio(v, e, peso_min=1, peso_max=1, semente=0):
    """Grafo ND conexo com v vértices e e arestas.

    Primeiro cria uma árvore aleatória (garante conexidade) e depois
    completa com arestas aleatórias até atingir e.
    """
    rnd = random.Random(semente)
    g = Grafo(direcionado=False)
    for i in range(v):
        g.adicionar_vertice(i)
    existentes = set()
    for i in range(1, v):
        j = rnd.randrange(i)
        existentes.add((j, i))
        g.adicionar_aresta(j, i, rnd.randint(peso_min, peso_max))
    while len(existentes) < e:
        a, b = rnd.randrange(v), rnd.randrange(v)
        if a == b:
            continue
        a, b = min(a, b), max(a, b)
        if (a, b) in existentes:
            continue
        existentes.add((a, b))
        g.adicionar_aresta(a, b, rnd.randint(peso_min, peso_max))
    return g


def grafo_cadeia(v, peso=1):
    """Grafo esparso em cadeia longa: 0 - 1 - 2 - ... - (v-1)."""
    g = Grafo(direcionado=False)
    for i in range(v - 1):
        g.adicionar_aresta(i, i + 1, peso)
    return g
