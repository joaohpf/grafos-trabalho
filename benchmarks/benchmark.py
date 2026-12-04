"""Bateria de benchmarks (Etapa 3).

Uso:  python -m benchmarks.benchmark            (V = 1.000, 10.000 e 50.000)
      python -m benchmarks.benchmark --rapido   (V = 200, 500, 1.000 – teste rápido)
      Opções: --pares N (pares origem/destino por grafo), --repeticoes N

Cenários:
 1. Pesos uniformes (w = 1)        – grafo aleatório conexo, E = 3V
 2. Pesos variados (1 <= w <= 100) – grafo aleatório conexo, E = 3V
 3. Estresse: cadeia longa          – 0-1-2-...-(V-1), E = V-1

Métricas (média sobre os pares origem/destino): tempo de execução, pico de memória
(tracemalloc), nós visitados, tamanho máximo da fronteira e custo do caminho.
Saída: resultados/resultados.csv e resultados/*.png
"""
import argparse
import csv
import os
import random
import statistics
import sys
import time
import tracemalloc

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from src.algoritmos import bfs, dfs, dfs_recursivo, dijkstra  # noqa: E402
from benchmarks.geradores import grafo_aleatorio, grafo_cadeia  # noqa: E402

PASTA = os.path.join(os.path.dirname(__file__), "..", "resultados")
ALGORITMOS = {"BFS": bfs, "DFS": dfs, "Dijkstra": dijkstra}


def peso_caminho(g, caminho):
    """Soma os pesos das arestas de um caminho (custo real da rota)."""
    total = 0
    for a, b in zip(caminho, caminho[1:]):
        total += min(w for v, w in g.vizinhos(a) if v == b)
    return total


def medir(func, g, o, d, repeticoes):
    """Executa func(g, o, d): tempo médio em ms e pico de memória em KiB."""
    tempos = []
    for _ in range(repeticoes):
        t0 = time.perf_counter()
        res = func(g, o, d)
        tempos.append(time.perf_counter() - t0)
    tracemalloc.start()
    func(g, o, d)
    _, pico = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return res, statistics.mean(tempos) * 1000, pico / 1024


def cenarios(tamanhos):
    """Gera (nome do cenário, V, grafo) para cada tamanho e cenário."""
    for v in tamanhos:
        yield "1-uniforme", v, grafo_aleatorio(v, 3 * v, 1, 1, semente=v)
        yield "2-variado", v, grafo_aleatorio(v, 3 * v, 1, 100, semente=v)
        yield "3-cadeia", v, grafo_cadeia(v)


def pares(cenario, v, k):
    """Cenários 1 e 2: k pares (origem, destino) aleatórios; cenário 3: extremos da cadeia."""
    if cenario == "3-cadeia":
        return [(0, v - 1)]
    rnd = random.Random(v)
    return [tuple(rnd.sample(range(v), 2)) for _ in range(k)]


def testar_recursao(g, o, d):
    """DFS recursiva com o limite padrão e com limite ampliado."""
    padrao = sys.getrecursionlimit()
    try:
        dfs_recursivo(g, o, d)
        obs = "limite padrão: ok"
    except RecursionError:
        obs = f"limite padrão ({padrao}): RecursionError"
    sys.setrecursionlimit(max(padrao, g.num_vertices() * 2 + 100))
    try:
        r = dfs_recursivo(g, o, d)
        obs += f" | limite ampliado: ok (profundidade {r.max_fronteira})"
    except (RecursionError, MemoryError) as e:
        obs += f" | limite ampliado: {type(e).__name__}"
    finally:
        sys.setrecursionlimit(padrao)
    return obs


def main():
    """Executa a bateria de benchmarks e salva CSV e gráficos em resultados/."""
    ap = argparse.ArgumentParser()
    ap.add_argument("--rapido", action="store_true")
    ap.add_argument("--repeticoes", type=int, default=3)
    ap.add_argument("--pares", type=int, default=10)
    args = ap.parse_args()
    tamanhos = [200, 500, 1000] if args.rapido else [1_000, 10_000, 50_000]
    os.makedirs(PASTA, exist_ok=True)

    linhas = []
    for cenario, v, g in cenarios(tamanhos):
        lista_pares = pares(cenario, v, args.pares)
        caminhos = {}
        for nome, func in ALGORITMOS.items():
            acc = {k: [] for k in ("t", "m", "vis", "fr", "sal", "custo")}
            caminhos[nome] = []
            for o, d in lista_pares:
                res, ms, kib = medir(func, g, o, d, args.repeticoes)
                acc["t"].append(ms); acc["m"].append(kib)
                acc["vis"].append(res.visitados); acc["fr"].append(res.max_fronteira)
                acc["sal"].append(len(res.caminho) - 1)
                acc["custo"].append(peso_caminho(g, res.caminho))
                caminhos[nome].append(res.caminho)
            m = {k: statistics.mean(x) for k, x in acc.items()}
            linhas.append({
                "cenario": cenario, "V": v, "E": g.num_arestas(), "algoritmo": nome,
                "pares": len(lista_pares), "tempo_ms": round(m["t"], 3),
                "memoria_kib": round(m["m"], 1), "visitados": round(m["vis"], 1),
                "max_fronteira": round(m["fr"], 1), "saltos": round(m["sal"], 1),
                "custo_pesos": round(m["custo"], 1), "obs": "",
            })
            print(f"{cenario:10} V={v:<6} {nome:8} {m['t']:9.2f} ms {m['m']:9.1f} KiB "
                  f"visit={m['vis']:<8.0f} fronteira={m['fr']:<8.0f} "
                  f"saltos={m['sal']:<8.1f} custo={m['custo']:.1f}")
        # comparação de rotas BFS x Dijkstra
        iguais = sum(a == b for a, b in zip(caminhos["BFS"], caminhos["Dijkstra"]))
        mesmo_custo = sum(len(a) == len(b) for a, b in zip(caminhos["BFS"], caminhos["Dijkstra"]))
        obs = f"BFS x Dijkstra: {iguais}/{len(lista_pares)} rotas idênticas, " \
              f"{mesmo_custo}/{len(lista_pares)} com o mesmo nº de saltos"
        if cenario == "3-cadeia":
            obs += " | DFS recursiva -> " + testar_recursao(g, 0, v - 1)
        linhas[-1]["obs"] = obs
        print("   ", obs)

    with open(os.path.join(PASTA, "resultados.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(linhas[0].keys()))
        w.writeheader()
        w.writerows(linhas)
    gerar_graficos(linhas)
    print(f"\nResultados salvos em {os.path.abspath(PASTA)}")


def gerar_graficos(linhas):
    """Gera os gráficos Tempo x Vértices e Memória x Vértices (um painel por cenário)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    cores = {"BFS": "#257de0", "DFS": "#f47230", "Dijkstra": "#00b894"}
    marcas = {"BFS": "o", "DFS": "s", "Dijkstra": "^"}
    titulos = {"1-uniforme": "Cenário 1 – pesos uniformes",
               "2-variado": "Cenário 2 – pesos variados",
               "3-cadeia": "Cenário 3 – cadeia longa"}
    plt.rcParams.update({"font.size": 8, "axes.spines.top": False,
                         "axes.spines.right": False, "axes.edgecolor": "#9c9c9c",
                         "axes.titlesize": 9, "legend.frameon": False})

    for metrica, rotulo, arq in [("tempo_ms", "Tempo (ms)", "grafico_tempo.png"),
                                 ("memoria_kib", "Pico de memória (KiB)", "grafico_memoria.png")]:
        fig, eixos = plt.subplots(1, 3, figsize=(7.2, 2.4), sharey=False)
        for ax, (cen, titulo) in zip(eixos, titulos.items()):
            for alg in ALGORITMOS:
                pts = [(l["V"], l[metrica]) for l in linhas
                       if l["cenario"] == cen and l["algoritmo"] == alg]
                xs, ys = zip(*pts)
                ax.plot(xs, ys, color=cores[alg], marker=marcas[alg], markersize=5,
                        linewidth=2, label=alg)
            ax.set_xscale("log")
            ax.set_yscale("log")
            ax.set_title(titulo)
            ax.set_xlabel("Vértices (V)")
            ax.grid(True, which="major", color="#e5e5e5", linewidth=0.6)
        eixos[0].set_ylabel(rotulo)
        eixos[0].legend(loc="upper left")
        fig.tight_layout()
        fig.savefig(os.path.join(PASTA, arq), dpi=200)
        plt.close(fig)


if __name__ == "__main__":
    main()
