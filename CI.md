# CI: julgamento das soluções e atualização do mapeamento

Este documento explica a automação que testa cada solução e marca o status dela no [`mapeamento.md`](mapeamento.md).

## O que mudou

| Arquivo | O que é |
| :--- | :--- |
| `mapeamento.md` | Ganhou os 14 problemas da Maratona SBC 2026 (Primeira Fase), com o resumo por tema recalculado (65 problemas no total). |
| `scripts/judge.py` | Compila e roda cada solução contra os testes dela e atualiza as caixas de status do `mapeamento.md`. |
| `.github/workflows/update-mapeamento.yml` | Workflow do GitHub Actions que roda o `judge.py` em cada PR e commita a tabela atualizada. |
| `2026/tests/F/` | Os três exemplos do enunciado do problema F (Flor), primeiro problema com testes. |

## Convenções

```
<ano>/
  <ano>_<LETRA>.<ext>        solução    (ex.: 2026/2026_F.cpp)
  tests/<LETRA>/<k>.in       entrada do teste k
  tests/<LETRA>/<k>.out      saída esperada do teste k
```

- Extensões aceitas: `.cpp` (C++20), `.c` (C17), `.py` (Python 3) e `.java` (a classe pública pode ter qualquer nome).
- O ano e a letra do nome do arquivo ligam a solução à linha da tabela (coluna **Edição** começando pelo ano e coluna **Prob.** com a letra).

## Como o julgamento funciona

Para cada solução encontrada, o `judge.py`:

1. compila o arquivo (quando a linguagem pede);
2. roda cada `tests/<LETRA>/*.in` com limite de 10 segundos por teste;
3. compara a saída com o `.out` **por tokens**, ou seja, ignora espaços e quebras de linha a mais;
4. imprime `PASS` ou `FAIL` com o motivo (erro de compilação, erro de execução, tempo limite excedido ou resposta errada, mostrando o esperado e o obtido).

No fim, cada linha do `mapeamento.md` fica:

- `[x]` se a solução existe e passou em **todos** os testes;
- `[ ]` caso contrário (sem solução, sem testes ou com alguma falha).

O script termina com código 1 se alguma solução falhar ou não tiver testes, o que deixa o check do PR vermelho.

## O workflow

- **Quando roda:** em todo PR que mexe em uma pasta de ano (`2022/`, `2026/`, …) ou no próprio `scripts/judge.py`. Também pode ser disparado à mão pela aba **Actions** (`workflow_dispatch`).
- **O que faz:** roda o `judge.py` e, se o `mapeamento.md` mudou, commita `chore: atualiza status no mapeamento` na branch do PR. Esse commit acontece mesmo quando algum teste falha, para a tabela refletir o que passou.
- **Sem loop:** o push feito com o `GITHUB_TOKEN` não dispara o workflow de novo.

### Permissão de escrita

O workflow pede `contents: write`. Se o push falhar com 403, habilite em
**Settings → Actions → General → Workflow permissions → "Read and write permissions"**.
PRs vindos de fork não conseguem fazer esse push.

## Rodando localmente

```bash
python scripts/judge.py
```

É preciso ter o compilador da linguagem no PATH (`g++`/`gcc` para C/C++, `javac`/`java` para Java). O runner do GitHub (`ubuntu-latest`) já vem com todos eles.

## Adicionando um exercício

1. Crie `<ano>/<ano>_<LETRA>.<ext>` com a solução.
2. Crie `<ano>/tests/<LETRA>/1.in` e `1.out` (e quantos mais quiser), por exemplo com os exemplos do enunciado.
3. Abra o PR. O check mostra se passou e a caixa no `mapeamento.md` é marcada automaticamente.

## Limitações conhecidas

- **Problemas com mais de uma resposta válida** (construtivos ou com corretor especial) falham na comparação exata mesmo com a resposta certa. Em 2026, é o caso do **N** (Chaves da Nlogônia); o **L** (Labirinto) nem tem exemplo. Eles vão precisar de um corretor próprio.
- **Solução sem testes conta como falha.** Inclua os `.in`/`.out` no mesmo PR da solução.
- **Saídas com ponto flutuante** são comparadas como texto, sem tolerância.
