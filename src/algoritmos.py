"""BFS, DFS e Dijkstra (Etapa 2).

Cada função recebe (grafo, origem, destino) e devolve um ResultadoCaminho com:
- caminho: sequência de vértices (lista vazia se não houver rota);
- custo: nº de saltos (BFS/DFS) ou soma dos pesos (Dijkstra);
- visitados: total de nós visitados (retirados da estrutura e processados);
- max_fronteira: tamanho máximo da fila / pilha / min-heap.
"""
import heapq
from collections import deque
from dataclasses import dataclass, field


@dataclass
class ResultadoCaminho:
    """Resultado padronizado devolvido por bfs, dfs, dfs_recursivo e dijkstra."""
    algoritmo: str
    caminho: list = field(default_factory=list)
    custo: float = float("inf")
    visitados: int = 0
    max_fronteira: int = 0

    @property
    def encontrado(self):
        """True se existe caminho entre origem e destino."""
        return len(self.caminho) > 0


def _reconstruir(pais, origem, destino):
    """Monta o caminho de origem a destino seguindo o dicionário de pais."""
    if destino not in pais:
        return []
    caminho = []
    v = destino
    while v is not None:
        caminho.append(v)
        v = pais[v]
    caminho.reverse()
    return caminho if caminho[0] == origem else []


def bfs(grafo, origem, destino):
    """Busca em largura com fila comum (deque). Garante o menor nº de saltos."""
    res = ResultadoCaminho("BFS")
    if origem not in grafo.adj:
        return res
    pais = {origem: None}
    fila = deque([origem])
    res.max_fronteira = 1
    while fila:
        u = fila.popleft()
        res.visitados += 1
        if u == destino:
            break
        for v, _ in grafo.vizinhos(u):
            if v not in pais:
                pais[v] = u
                fila.append(v)
        if len(fila) > res.max_fronteira:
            res.max_fronteira = len(fila)
    res.caminho = _reconstruir(pais, origem, destino)
    if res.caminho:
        res.custo = len(res.caminho) - 1
    return res


def dfs(grafo, origem, destino):
    """Busca em profundidade iterativa com pilha explícita (lista).

    Não garante caminho mínimo: devolve o primeiro caminho encontrado.
    """
    res = ResultadoCaminho("DFS")
    if origem not in grafo.adj:
        return res
    pais = {origem: None}
    visitados = set()
    pilha = [origem]
    res.max_fronteira = 1
    while pilha:
        u = pilha.pop()
        if u in visitados:
            continue
        visitados.add(u)
        res.visitados += 1
        if u == destino:
            break
        # empilha em ordem reversa para explorar na ordem da lista de adjacência
        for v, _ in reversed(grafo.vizinhos(u)):
            if v not in visitados:
                pais[v] = u
                pilha.append(v)
        if len(pilha) > res.max_fronteira:
            res.max_fronteira = len(pilha)
    res.caminho = _reconstruir(pais, origem, destino) if destino in visitados else []
    if res.caminho:
        res.custo = len(res.caminho) - 1
    return res


def dfs_recursivo(grafo, origem, destino):
    """DFS recursiva (usa a pilha de chamadas do Python).

    Usada no cenário de estresse para mostrar o estouro de recursão (RecursionError).
    max_fronteira = profundidade máxima de recursão atingida.
    """
    res = ResultadoCaminho("DFS-rec")
    if origem not in grafo.adj:
        return res
    visitados = set()
    caminho = []

    def visitar(u, prof):
        """Visita u recursivamente; retorna True quando alcança o destino."""
        visitados.add(u)
        res.visitados += 1
        caminho.append(u)
        if prof > res.max_fronteira:
            res.max_fronteira = prof
        if u == destino:
            return True
        for v, _ in grafo.vizinhos(u):
            if v not in visitados and visitar(v, prof + 1):
                return True
        caminho.pop()
        return False

    if visitar(origem, 1):
        res.caminho = caminho
        res.custo = len(caminho) - 1
    return res


def dijkstra(grafo, origem, destino):
    """Dijkstra com min-heap (heapq) e remoção preguiçosa (lazy deletion).

    Garante o caminho de menor soma de pesos (pesos positivos).
    """
    res = ResultadoCaminho("Dijkstra")
    if origem not in grafo.adj:
        return res
    dist = {origem: 0}
    pais = {origem: None}
    fechados = set()
    heap = [(0, 0, origem)]  # (distância, desempate, vértice)
    contador = 1
    res.max_fronteira = 1
    while heap:
        d, _, u = heapq.heappop(heap)
        if u in fechados:
            continue  # entrada obsoleta
        fechados.add(u)
        res.visitados += 1
        if u == destino:
            break
        for v, w in grafo.vizinhos(u):
            nd = d + w
            if v not in fechados and nd < dist.get(v, float("inf")):
                dist[v] = nd
                pais[v] = u
                heapq.heappush(heap, (nd, contador, v))
                contador += 1
        if len(heap) > res.max_fronteira:
            res.max_fronteira = len(heap)
    if destino in fechados:
        res.caminho = _reconstruir(pais, origem, destino)
        res.custo = dist[destino]
    return res
