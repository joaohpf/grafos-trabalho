"""Testes automatizados (pytest): leitor do grafo, BFS, DFS, Dijkstra e cenário de estresse."""
import os
import random
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from src.grafo import Grafo  # noqa: E402
from src.algoritmos import bfs, dfs, dfs_recursivo, dijkstra  # noqa: E402
from benchmarks.geradores import grafo_aleatorio, grafo_cadeia  # noqa: E402

DADOS = os.path.join(os.path.dirname(__file__), "..", "dados", "campus.txt")


@pytest.fixture
def campus():
    """Grafo de exemplo do enunciado (dados/campus.txt)."""
    return Grafo.de_arquivo(DADOS)


def custo_real(g, caminho):
    """Soma os pesos das arestas do caminho, conferindo que elas existem."""
    total = 0
    for a, b in zip(caminho, caminho[1:]):
        pesos = [w for v, w in g.vizinhos(a) if v == b]
        assert pesos, f"aresta inexistente {a}-{b}"
        total += min(pesos)
    return total


# ---------- Etapa 1: grafo e leitor ----------
def test_leitor_campus(campus):
    assert campus.num_vertices() == 8
    assert campus.num_arestas() == 11
    assert not campus.direcionado
    assert ("CampusCentral", 3) in campus.vizinhos("BlocoEngenharia")  # ND: volta


def test_peso_invalido():
    g = Grafo()
    with pytest.raises(ValueError):
        g.adicionar_aresta("A", "B", 0)


def test_direcionado():
    g = Grafo(direcionado=True)
    g.adicionar_aresta("A", "B", 1)
    assert g.vizinhos("B") == []
    assert not bfs(g, "B", "A").encontrado


def test_salvar_e_ler(tmp_path, campus):
    arq = tmp_path / "copia.txt"
    campus.salvar(arq)
    g2 = Grafo.de_arquivo(arq)
    assert g2.num_vertices() == 8 and g2.num_arestas() == 11


# ---------- Etapa 2: algoritmos ----------
def test_bfs_menor_saltos(campus):
    r = bfs(campus, "CampusCentral", "HospitalEscola")
    assert r.custo == 2
    assert r.caminho == ["CampusCentral", "BlocoSaude", "HospitalEscola"]


def test_dijkstra_menor_custo(campus):
    r = dijkstra(campus, "CampusCentral", "HospitalEscola")
    assert r.custo == 14
    assert r.caminho == ["CampusCentral", "DataCenter", "ServidorBorda", "HospitalEscola"]


def test_dfs_caminho_valido(campus):
    r = dfs(campus, "CampusCentral", "HospitalEscola")
    assert r.caminho[0] == "CampusCentral" and r.caminho[-1] == "HospitalEscola"
    assert r.custo == len(r.caminho) - 1
    custo_real(campus, r.caminho)  # todas as arestas existem


def test_origem_igual_destino(campus):
    for alg in (bfs, dfs, dijkstra):
        r = alg(campus, "LabIA", "LabIA")
        assert r.caminho == ["LabIA"] and r.custo == 0


def test_sem_caminho():
    g = Grafo()
    g.adicionar_aresta("A", "B", 1)
    g.adicionar_vertice("C")
    for alg in (bfs, dfs, dijkstra):
        r = alg(g, "A", "C")
        assert not r.encontrado and r.custo == float("inf")


def test_metricas_preenchidas(campus):
    for alg in (bfs, dfs, dijkstra):
        r = alg(campus, "CampusCentral", "HospitalEscola")
        assert r.visitados > 0 and r.max_fronteira > 0


# ---------- Propriedades em grafos aleatórios ----------
@pytest.mark.parametrize("semente", range(5))
def test_pesos_uniformes_bfs_igual_dijkstra(semente):
    g = grafo_aleatorio(300, 900, peso_min=1, peso_max=1, semente=semente)
    a = bfs(g, 0, 299)
    b = dijkstra(g, 0, 299)
    assert a.custo == b.custo  # w = 1 => mesmo nº de saltos


@pytest.mark.parametrize("semente", range(5))
def test_dijkstra_nunca_pior(semente):
    g = grafo_aleatorio(300, 900, peso_min=1, peso_max=100, semente=semente)
    d = dijkstra(g, 0, 299)
    for r in (bfs(g, 0, 299), dfs(g, 0, 299)):
        assert d.custo <= custo_real(g, r.caminho)
        assert d.custo == custo_real(g, d.caminho)


def test_bfs_nunca_mais_saltos():
    g = grafo_aleatorio(500, 1500, 1, 100, semente=42)
    assert bfs(g, 0, 499).custo <= len(dijkstra(g, 0, 499).caminho) - 1
    assert bfs(g, 0, 499).custo <= dfs(g, 0, 499).custo


# ---------- Cenário de estresse ----------
def test_cadeia_longa_dfs_iterativa_ok():
    g = grafo_cadeia(20_000)
    r = dfs(g, 0, 19_999)
    assert r.custo == 19_999


def test_cadeia_longa_dfs_recursiva_estoura():
    g = grafo_cadeia(5_000)
    with pytest.raises(RecursionError):
        dfs_recursivo(g, 0, 4_999)


def test_dfs_recursiva_pequena(campus):
    r = dfs_recursivo(campus, "CampusCentral", "HospitalEscola")
    assert r.caminho == dfs(campus, "CampusCentral", "HospitalEscola").caminho
