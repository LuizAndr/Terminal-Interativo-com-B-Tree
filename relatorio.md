#  Relatório de Análise Empírica de Desempenho - Árvore B+

---

##  Objetivo

O objetivo desta análise é avaliar empiricamente o desempenho da implementação da **Árvore B+** com operações de:

- Inserção
- Busca
- Remoção

A análise compara o tempo de execução dessas operações com suas complexidades assintóticas esperadas. Para uma árvore com `n` chaves, cada operação percorre um caminho da raiz até uma folha, cuja altura é proporcional a `log n`:

| Operação   | Complexidade por operação | Custo de `n` operações |
|------------|---------------------------|------------------------|
| Inserção   | O(log n)                  | O(n log n)             |
| Busca      | O(log n)                  | O(n log n)             |
| Remoção    | O(log n)                  | O(n log n)             |

---

##  Metodologia

O script `benchmark.py` foi usado para executar testes automatizados com entradas de tamanhos variados, numa árvore de ordem 4:

- **n = 10.000**
- **n = 100.000**
- **n = 1.000.000**

Para cada tamanho `n`, foram geradas `n` chaves distintas (strings aleatórias de 8 letras, com semente fixa para que o experimento seja reproduzível) e medidos com `time.perf_counter()`:

1. O tempo para inserir as `n` chaves.
2. O tempo para buscar as `n` chaves inseridas.
3. O tempo para remover as `n` chaves (ao final, o script confere que a árvore ficou vazia).

Como cada medição cobre `n` operações, o **tempo total** cresce como `n log n`. Para comparar com a complexidade `O(log n)` de uma operação, dividimos o total por `n`, obtendo o **tempo médio por operação**. Os dois valores aparecem na tabela e no gráfico (`Grafico.png`).

---

##  Corretude

Antes de medir desempenho, é preciso garantir que a árvore está correta. O script `testes.py` executa 1.000 cenários aleatórios (ordens 3 a 7) de inserções e remoções intercaladas até esvaziar a árvore e, após **cada** operação, verifica:

- se toda chave presente é encontrada com o valor correto e as removidas não são mais encontradas;
- se a lista encadeada de folhas contém todas as chaves, em ordem;
- as propriedades estruturais da árvore B+: ocupação mínima e máxima de folhas e nós internos, chaves separadoras coerentes com as subárvores, ponteiros de pai corretos e todas as folhas na mesma altura.

```bash
python testes.py
```

Esses testes revelaram um erro na versão anterior da remoção: ao emprestar uma chave de um irmão, as **folhas** eram tratadas como nós internos (a chave separadora do pai era copiada para a folha no lugar da chave emprestada). Com isso, chaves existentes deixavam de ser encontradas (por exemplo, com `mkdir a` … `mkdir e` seguido de `rm a`, o comando `cd c` falhava). O empréstimo foi corrigido para mover a própria chave (com seu valor) entre folhas e atualizar o separador do pai, mantendo a rotação pelo pai apenas para nós internos.

---

##  Estrutura Hierárquica das Árvores B+

###  Representação Visual

O sistema fakerational organiza os arquivos e diretórios usando **árvores B+ aninhadas**. É importante distinguir duas árvores diferentes:

- A **árvore de diretórios** (o sistema de arquivos): `/` contém `projetos`, que contém `relatorios` e `testes`, etc.
- A **árvore B+** que existe **dentro de cada diretório**: cada `Directory` possui sua própria instância de `BplusTree`, que indexa os filhos daquele diretório pelo nome.

Na B+ de um diretório, a **chave** é o nome do item e o **valor** guardado na folha é o objeto correspondente (`File` ou `Directory`). Um subdiretório, portanto, é um *valor* armazenado em uma folha da B+ do diretório pai, e ele mesmo carrega outra B+ com seus próprios filhos. Arquivos e diretórios não são nós da B+: os nós internos da B+ contêm apenas chaves separadoras e ponteiros, usados para guiar a busca.

Como as folhas da B+ ficam ordenadas e encadeadas, o comando `ls` lista o conteúdo de um diretório em **ordem alfabética** apenas percorrendo as folhas.

Abaixo está um exemplo visual de como o sistema constrói esse conjunto de árvores,
sendo em azul os nós (nodes) e em amarelo as folhas (leafs):

![Estrutura de Árvores B+](Esquema_visual.png)

### Comandos que geram essa estrutura

Os seguintes comandos do terminal produzem exatamente a hierarquia da imagem acima:

```bash
fakerational:~$ mkdir projetos
fakerational:~$ cd projetos
fakerational:~/projetos$ touch plano.txt
fakerational:~/projetos$ mkdir relatorios
fakerational:~/projetos$ mkdir testes
fakerational:~/projetos$ cd relatorios
fakerational:~/projetos/relatorios$ touch abril.pdf
fakerational:~/projetos/relatorios$ touch maio.pdf
fakerational:~/projetos/relatorios$ cd ..
fakerational:~/projetos$ cd testes
fakerational:~/projetos/testes$ touch unit.py
fakerational:~/projetos/testes$ touch integracao.py

```


### Resultados Experimentais

A tabela abaixo apresenta os tempos medidos (Python 3, árvore de ordem 4). Busca e remoção foram aplicadas a todos os elementos presentes na árvore.

#### Tempos Medidos

| Tamanho (n) | Operação | Tempo total (s) | Tempo por operação (µs) |
| :--- | :--- | ---: | ---: |
| 10.000 | Inserção | 0,04 | 3,75 |
| 10.000 | Busca | 0,02 | 2,29 |
| 10.000 | Remoção | 0,04 | 3,51 |
| 100.000 | Inserção | 0,70 | 6,96 |
| 100.000 | Busca | 0,46 | 4,59 |
| 100.000 | Remoção | 0,57 | 5,74 |
| 1.000.000 | Inserção | 14,43 | 14,43 |
| 1.000.000 | Busca | 7,50 | 7,50 |
| 1.000.000 | Remoção | 9,63 | 9,63 |

Para referência, `log₂ n` vale aproximadamente 13,3; 16,6 e 19,9 para os três tamanhos, e a altura medida da árvore foi 8, 10 e 12 níveis.

#### Gráfico de Desempenho

O gráfico da esquerda mostra o tempo total; o da direita, o tempo médio por operação. O eixo `n` está em escala logarítmica, de modo que uma curva `O(log n)` aparece como uma reta.

![Gráfico de Desempenho](Grafico.png)

---

### Análise Comparativa

- **Tempo total:** cada vez que `n` é multiplicado por 10, o tempo total aumenta entre 10 e 20 vezes. Isso é o esperado para `n` operações de custo `O(log n)`, ou seja, `O(n log n)`. O tempo total **não** cresce de forma logarítmica, e nem deveria: ele soma `n` operações.
- **Tempo por operação:** é a grandeza que deve ser comparada com `O(log n)`. Ele cresce de forma lenta e aproximadamente linear no gráfico em escala log, o que é compatível com crescimento logarítmico. A altura da árvore, que determina quantos nós cada operação visita, cresceu de 8 para 12 níveis (1,5×) enquanto `n` cresceu 100×.
- **Efeitos práticos acima do modelo teórico:** de `n = 10⁴` para `n = 10⁶` o tempo por operação cresceu entre 3 e 4 vezes, mais que o aumento de 1,5× na altura. A análise assintótica conta apenas comparações e acessos a nós; na prática, com milhões de objetos Python na memória, cada acesso a um nó passa a ter mais faltas de cache (*cache misses*), e o coletor de lixo do Python é acionado com mais frequência e percorre mais objetos. Repetindo o experimento com o coletor de lixo desligado (`gc.disable()`), o tempo de inserção para `n = 10⁶` caiu de 14,4 µs para 9,1 µs por operação, o que confirma parte desse efeito.
- **Custo de inserção:** foi a operação mais cara, pois além de descer a árvore ela divide nós cheios (*splits*) e propaga chaves para os pais, criando novos objetos.
- **Eficiência da busca:** foi a operação mais rápida, já que apenas desce da raiz até uma folha, sem modificar a árvore.
- **Custo de remoção:** ficou entre os dois, por causa dos empréstimos entre irmãos e das fusões de nós necessários para manter a ocupação mínima.

Em resumo, os resultados são consistentes com `O(log n)` por operação e `O(n log n)` para o conjunto de `n` operações, com um custo adicional, para `n` grande, que vem da hierarquia de memória e do gerenciamento de memória do Python, e não do algoritmo.
