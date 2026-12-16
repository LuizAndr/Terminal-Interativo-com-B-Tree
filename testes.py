"""Testes de correção da Árvore B+.

Executa inserções e remoções aleatórias e, após cada operação, confere:
- se toda chave presente é encontrada com o valor certo (e as removidas não);
- se as folhas, lidas pela lista encadeada, estão em ordem e completas;
- as propriedades estruturais da árvore B+ (ocupação mínima e máxima dos nós,
  separadores coerentes, ponteiros de pai, todas as folhas na mesma altura).

Uso: python testes.py
"""
import random

from arvore import BplusTree


def verificar_estrutura(tree):
    folhas_altura = set()

    def visitar(node, depth, lo, hi):
        # todas as chaves do nó devem estar no intervalo [lo, hi)
        for k in node.keys:
            assert lo is None or k >= lo, f"chave {k} menor que o limite {lo}"
            assert hi is None or k < hi, f"chave {k} não é menor que o limite {hi}"
        assert node.keys == sorted(node.keys), "chaves fora de ordem em um nó"

        eh_raiz = node is tree.root
        if node.is_leaf:
            folhas_altura.add(depth)
            assert len(node.keys) == len(node.values), "folha com chaves e valores desalinhados"
            assert len(node.keys) <= tree.order - 1, "folha acima da capacidade"
            if not eh_raiz:
                assert len(node.keys) >= tree._min_keys(node), "folha abaixo do mínimo"
            return

        assert len(node.pointers) == len(node.keys) + 1, "nó interno com ponteiros != chaves + 1"
        assert len(node.pointers) <= tree.order, "nó interno acima da capacidade"
        if eh_raiz:
            assert len(node.pointers) >= 2, "raiz interna com um único filho"
        else:
            assert len(node.keys) >= tree._min_keys(node), "nó interno abaixo do mínimo"

        limites = [lo] + node.keys + [hi]
        for i, filho in enumerate(node.pointers):
            assert filho.parent is node, "ponteiro de pai incorreto"
            visitar(filho, depth + 1, limites[i], limites[i + 1])

    assert tree.root.parent is None, "raiz com pai"
    visitar(tree.root, 0, None, None)
    assert len(folhas_altura) <= 1, "folhas em alturas diferentes"


def verificar(tree, esperado, removidas):
    verificar_estrutura(tree)
    for k, v in esperado.items():
        assert tree.search(k) == v, f"search({k!r}) = {tree.search(k)!r}, esperado {v!r}"
    for k in removidas:
        assert tree.search(k) is None, f"chave removida {k!r} ainda encontrada"
    assert tree.get_all_leaf_keys() == sorted(esperado), "folhas encadeadas incorretas"
    assert tree.get_all_values() == [esperado[k] for k in sorted(esperado)]


def teste_aleatorio(order, seed, n=80):
    rnd = random.Random(seed)
    tree = BplusTree(order)
    esperado, removidas = {}, set()

    chaves = rnd.sample(range(n * 3), n)
    for k in chaves:
        tree.insert(k, f"v{k}")
        esperado[k] = f"v{k}"
        verificar(tree, esperado, removidas)

    # remoções intercaladas com reinserções, até esvaziar a árvore
    rnd.shuffle(chaves)
    for i, k in enumerate(chaves):
        tree.delete(k)
        del esperado[k]
        removidas.add(k)
        verificar(tree, esperado, removidas)
        if i % 7 == 0:
            novo = rnd.randrange(n * 3, n * 6)
            tree.insert(novo, f"v{novo}")
            esperado[novo] = f"v{novo}"
            removidas.discard(novo)
            verificar(tree, esperado, removidas)

    for k in list(esperado):
        tree.delete(k)
        del esperado[k]
        removidas.add(k)
        verificar(tree, esperado, removidas)
    assert tree.is_empty()


def teste_terminal():
    # cenário que falhava antes da correção: remover 'a' fazia 'c' sumir da busca
    from terminal import Directory, FileSystem

    fs = FileSystem()
    for nome in "abcde":
        fs.mkdir(nome)
    fs.rm("a")
    fs.cd("c")
    assert fs.cwd.name == "c", "cd c falhou depois de rm a"
    assert isinstance(fs.root.children.search("e"), Directory)


if __name__ == "__main__":
    total = 0
    for order in (3, 4, 5, 6, 7):
        for seed in range(200):
            teste_aleatorio(order, seed)
            total += 1
    teste_terminal()
    print(f"OK: {total} cenários aleatórios (ordens 3 a 7) e o teste do terminal passaram.")
