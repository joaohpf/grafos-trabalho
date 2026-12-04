"""Grafo ponderado com lista de adjacência (Etapa 1).

Suporta arestas direcionadas (D) ou não direcionadas (ND) com pesos positivos (w > 0).
"""


class Grafo:
    """Grafo ponderado representado por lista de adjacência (dicionário de listas)."""
    def __init__(self, direcionado=False):
        """Cria um grafo vazio; direcionado=True para arestas D, False para ND."""
        self.direcionado = direcionado
        self.adj = {}  # vertice -> lista de (vizinho, peso)
        self.arestas = []  # lista original de (u, v, peso)

    def adicionar_vertice(self, v):
        """Adiciona o vértice v, se ainda não existir."""
        if v not in self.adj:
            self.adj[v] = []

    def adicionar_aresta(self, u, v, peso=1):
        """Adiciona a aresta u -> v com peso > 0 (e v -> u se o grafo for ND).

        Lança ValueError se o peso não for positivo.
        """
        if peso <= 0:
            raise ValueError(f"Peso deve ser positivo (w > 0): {u}-{v} = {peso}")
        self.adicionar_vertice(u)
        self.adicionar_vertice(v)
        self.adj[u].append((v, peso))
        self.arestas.append((u, v, peso))
        if not self.direcionado:
            self.adj[v].append((u, peso))

    def vizinhos(self, v):
        """Retorna a lista de pares (vizinho, peso) de v."""
        return self.adj.get(v, [])

    def num_vertices(self):
        """Retorna o número de vértices."""
        return len(self.adj)

    def num_arestas(self):
        """Retorna o número de arestas cadastradas (cada aresta ND conta uma vez)."""
        return len(self.arestas)

    @classmethod
    def de_arquivo(cls, caminho):
        """Lê arquivo no formato:
        # comentários
        V E TIPO        (TIPO = D ou ND)
        origem destino peso
        """
        with open(caminho, encoding="utf-8") as f:
            linhas = [l.strip() for l in f if l.strip() and not l.strip().startswith("#")]
        if not linhas:
            raise ValueError("Arquivo vazio")
        cab = linhas[0].split()
        if len(cab) != 3:
            raise ValueError("Cabeçalho inválido: esperado 'V E TIPO'")
        v_esp, e, tipo = int(cab[0]), int(cab[1]), cab[2].upper()
        if tipo not in ("D", "ND"):
            raise ValueError("TIPO deve ser D ou ND")
        g = cls(direcionado=(tipo == "D"))
        for linha in linhas[1:]:
            partes = linha.split()
            if len(partes) != 3:
                raise ValueError(f"Linha inválida: {linha}")
            u, v, w = partes[0], partes[1], float(partes[2])
            g.adicionar_aresta(u, v, int(w) if w.is_integer() else w)
        if g.num_arestas() != e:
            raise ValueError(f"Esperado {e} arestas, lido {g.num_arestas()}")
        if g.num_vertices() != v_esp:
            raise ValueError(f"Esperado {v_esp} vértices, lido {g.num_vertices()}")
        return g

    def salvar(self, caminho):
        """Grava o grafo no mesmo formato de texto aceito por de_arquivo."""
        tipo = "D" if self.direcionado else "ND"
        arestas = self.arestas
        with open(caminho, "w", encoding="utf-8") as f:
            f.write("# Metadados: V E TIPO\n")
            f.write(f"{self.num_vertices()} {len(arestas)} {tipo}\n")
            f.write("# Arestas: u v peso\n")
            for u, v, w in arestas:
                f.write(f"{u} {v} {w}\n")
