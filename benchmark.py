import math
import random
import string
import time

import matplotlib.pyplot as plt

from arvore import BplusTree


def random_keys(n, length=8, seed=42):
    # gera n chaves distintas (strings aleatórias) com semente fixa, para reprodutibilidade
    rnd = random.Random(seed)
    keys = set()
    while len(keys) < n:
        keys.add(''.join(rnd.choices(string.ascii_lowercase, k=length)))
    keys = list(keys)
    rnd.shuffle(keys)
    return keys


def benchmark(tree_order, sizes):
    # para cada n, mede o tempo TOTAL de n operações e o tempo MÉDIO por operação
    results = {op: {"total": [], "por_op": []} for op in ("insertion", "search", "deletion")}

    for n in sizes:
        keys = random_keys(n)
        tree = BplusTree(tree_order)

        start = time.perf_counter()
        for key in keys:
            tree.insert(key, key)
        total = time.perf_counter() - start
        results["insertion"]["total"].append(total)
        results["insertion"]["por_op"].append(total / n)

        start = time.perf_counter()
        for key in keys:
            tree.search(key)
        total = time.perf_counter() - start
        results["search"]["total"].append(total)
        results["search"]["por_op"].append(total / n)

        start = time.perf_counter()
        for key in keys:
            tree.delete(key)
        total = time.perf_counter() - start
        results["deletion"]["total"].append(total)
        results["deletion"]["por_op"].append(total / n)

        assert tree.is_empty()

    return results


if __name__ == "__main__":
    tree_order = 4
    sizes = [10_000, 100_000, 1_000_000]

    results = benchmark(tree_order, sizes)

    nomes = {"insertion": "Inserção", "search": "Busca", "deletion": "Remoção"}
    print(f"{'n':>10} | {'operação':<9} | {'total (s)':>9} | {'por operação (µs)':>17}")
    for i, n in enumerate(sizes):
        for op, nome in nomes.items():
            r = results[op]
            print(f"{n:>10} | {nome:<9} | {r['total'][i]:>9.2f} | {r['por_op'][i] * 1e6:>17.2f}")
    print("log2(n):", [round(math.log2(n), 1) for n in sizes])

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.5))
    marcadores = {"insertion": "o", "search": "s", "deletion": "^"}

    for op, nome in nomes.items():
        ax1.plot(sizes, results[op]["total"], marker=marcadores[op], label=nome)
        ax2.plot(sizes, [t * 1e6 for t in results[op]["por_op"]], marker=marcadores[op], label=nome)

    ax1.set_title("Tempo total de n operações (cresce como n·log n)")
    ax1.set_ylabel("Tempo total (s)")
    ax2.set_title("Tempo médio por operação (cresce como log n)")
    ax2.set_ylabel("Tempo por operação (µs)")
    for ax in (ax1, ax2):
        ax.set_xscale("log")
        ax.set_xlabel("Número de elementos n (escala log)")
        ax.grid(True, which="both", alpha=0.4)
        ax.legend()
    ax2.set_ylim(bottom=0)

    fig.suptitle(f"Benchmark da Árvore B+ (ordem {tree_order})")
    fig.tight_layout()
    fig.savefig("Grafico.png", dpi=120)
    plt.show()
