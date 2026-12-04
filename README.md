# Trabalho Final – Estrutura de Dados 2 (ESW416)

Busca em grafos ponderados com **BFS**, **DFS** e **Dijkstra** usando lista de adjacência.

**Aluno:** João Henrique Porfirio Firmiano · **Prof.:** Me. Sandro Silva Moreira · UniRV

## Estrutura
```
src/grafo.py            Classe Grafo (D/ND, pesos > 0) + leitor de arquivo "origem destino peso"
src/algoritmos.py       bfs, dfs (pilha), dfs_recursivo, dijkstra (heapq) -> ResultadoCaminho
benchmarks/geradores.py Geradores: grafo aleatório conexo e cadeia longa
benchmarks/benchmark.py Bateria de benchmarks (V = 1.000, 10.000, 50.000) + gráficos
tests/                  Testes automatizados (pytest)
dados/campus.txt        Grafo de exemplo do enunciado
resultados/             CSV e gráficos gerados
relatorio/              Relatório técnico no padrão ABNT (PDF/DOCX)
```

## Como executar
Requisitos: Python 3.10+ (`pip install -r requirements.txt`).

```bash
python main.py dados/campus.txt CampusCentral HospitalEscola   # exemplo
python -m pytest -q                                            # testes
python -m benchmarks.benchmark                                 # benchmarks completos (~1 min)
python -m benchmarks.benchmark --rapido                        # versão rápida
```

## Formato do arquivo de entrada
```
# Metadados: V E TIPO      (TIPO = D ou ND)
8 11 ND
# Arestas: u v peso
CampusCentral BlocoEngenharia 3
```

## Retorno dos algoritmos (`ResultadoCaminho`)
| Campo | Significado |
|---|---|
| `caminho` | sequência de vértices da origem ao destino |
| `custo` | nº de saltos (BFS/DFS) ou soma dos pesos (Dijkstra) |
| `visitados` | total de nós retirados e processados |
| `max_fronteira` | tamanho máximo da fila / pilha / min-heap |
