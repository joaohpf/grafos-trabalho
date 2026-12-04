"""Exemplo de uso: python main.py dados/campus.txt CampusCentral HospitalEscola"""
import sys
from src.grafo import Grafo
from src.algoritmos import bfs, dfs, dijkstra

arq = sys.argv[1] if len(sys.argv) > 1 else "dados/campus.txt"
origem = sys.argv[2] if len(sys.argv) > 2 else "CampusCentral"
destino = sys.argv[3] if len(sys.argv) > 3 else "HospitalEscola"

g = Grafo.de_arquivo(arq)
print(f"Grafo: V={g.num_vertices()} E={g.num_arestas()} {'D' if g.direcionado else 'ND'}")
for alg in (bfs, dfs, dijkstra):
    r = alg(g, origem, destino)
    print(f"{r.algoritmo:9} custo={r.custo:<4} visitados={r.visitados:<3} "
          f"max_fronteira={r.max_fronteira:<3} caminho={' -> '.join(r.caminho)}")
