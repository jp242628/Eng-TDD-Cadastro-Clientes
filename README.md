# Cadastro de Clientes (CRUD desenvolvido com TDD)

CRUD de clientes em Python, desenvolvido com **TDD** (*Test-Driven Development*) como atividade
individual de **Engenharia de Software** — Ciência da Computação, UESC.

O sistema cadastra, consulta, atualiza e remove clientes (nome, CPF, e-mail e telefone), valida os
dados e guarda tudo em um banco SQLite. Pode ser usado como biblioteca (`ClienteService`) ou pela
linha de comando.

## Funcionalidades

| Operação | Comando | O que faz |
|----------|---------|-----------|
| **C**reate | `adicionar` | cadastra um cliente e mostra o `id` gerado |
| **R**ead | `buscar ID` | mostra um cliente pelo `id` |
| **R**ead | `listar [--nome TRECHO]` | lista os clientes em ordem alfabética, com filtro opcional por nome |
| **U**pdate | `atualizar ID [--nome ...]` | altera só os campos informados (`--telefone ""` apaga o telefone) |
| **D**elete | `remover ID` | apaga o cliente |

### Regras de negócio

| Campo | Regra |
|-------|-------|
| Nome | obrigatório, com pelo menos 2 caracteres (espaços das pontas são removidos) |
| CPF | obrigatório e válido (11 dígitos + dígitos verificadores; sequências como `111.111.111-11` são rejeitadas); aceito com ou sem máscara e **único** no cadastro |
| E-mail | obrigatório, no formato `usuario@dominio.ext`; guardado em minúsculas |
| Telefone | opcional; com DDD (10 ou 11 dígitos); guardado só com números |

Erros de negócio (dado inválido, CPF repetido, cliente inexistente) viram uma mensagem `Erro: ...`
na saída de erro e o programa termina com código de saída `1`.

## Tecnologias

* **Python 3.9+** (desenvolvido e testado com Python 3.12)
* **SQLite** (módulo `sqlite3` da biblioteca padrão) e **argparse** — o programa não precisa de nenhuma dependência externa
* **pytest** e **pytest-cov** — testes e cobertura
* **Sphinx** — documentação do código-fonte
* **Git** — controle de versão (um commit por etapa do ciclo TDD)

## Instalação

```bash
git clone <URL-DO-REPOSITORIO>
cd cadastro-clientes

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

pip install -r requirements-dev.txt
```

## Como usar

A partir da raiz do projeto:

```bash
python -m cadastro_clientes adicionar --nome "Maria Silva" --cpf 529.982.247-25 --email maria@exemplo.com --telefone "(73) 99999-8888"
python -m cadastro_clientes listar
python -m cadastro_clientes buscar 1
python -m cadastro_clientes atualizar 1 --email nova@exemplo.com
python -m cadastro_clientes remover 1
```

Os dados ficam no arquivo `clientes.db` (use `--db caminho.db` para outro arquivo). Ajuda:
`python -m cadastro_clientes --help`.

Exemplo de saída:

```text
$ python -m cadastro_clientes adicionar --nome "Maria Silva" --cpf 529.982.247-25 --email maria@exemplo.com
Cliente cadastrado: [1] Maria Silva | 529.982.247-25 | maria@exemplo.com | -

$ python -m cadastro_clientes adicionar --nome "Outra Maria" --cpf 52998224725 --email outra@exemplo.com
Erro: Já existe cliente com o CPF 52998224725.
```

Uso como biblioteca:

```python
from cadastro_clientes.repositorio import RepositorioSQLite
from cadastro_clientes.servico import ClienteService

servico = ClienteService(RepositorioSQLite("clientes.db"))
cliente = servico.cadastrar("Maria Silva", "529.982.247-25", "maria@exemplo.com")
print(servico.listar())
```

## Testes

```bash
python -m pytest                                                      # roda os testes e os doctests
python -m pytest --cov=cadastro_clientes --cov-report=term-missing    # com cobertura
python -m pytest --cov=cadastro_clientes --cov-report=html            # relatório em htmlcov/index.html
```

São 93 testes (85 testes automatizados + 8 exemplos das docstrings executados como *doctests*) e
cobertura de código de 98%. O `__main__.py` é executado por um teste em subprocesso, por isso a
ferramenta de cobertura não o contabiliza.

## Documentação do código-fonte

O código é documentado com *docstrings* no estilo Google (descrição, `Args`, `Returns`, `Raises` e
exemplos). O [Sphinx](https://www.sphinx-doc.org/) transforma essas docstrings em um site HTML.

**Gerar:**

```bash
python -m sphinx -b html docs docs/_build/html
```

(Alternativas: `make -C docs html` no Linux/macOS ou `docs\make.bat html` no Windows.)

**Visualizar:** abra o arquivo `docs/_build/html/index.html` no navegador (por exemplo,
`xdg-open docs/_build/html/index.html` no Linux, `open docs/_build/html/index.html` no macOS ou
`start docs\_build\html\index.html` no Windows). A página **Referência da API** traz todas as classes
e funções, com links para o código-fonte.

Sem instalar nada, também é possível ler a documentação no terminal:
`python -m pydoc cadastro_clientes.servico`.

## Estrutura do projeto

```text
cadastro-clientes/
├── cadastro_clientes/          # código-fonte
│   ├── __main__.py             #   permite: python -m cadastro_clientes
│   ├── cli.py                  #   interface de linha de comando (argparse)
│   ├── excecoes.py             #   exceções de negócio
│   ├── modelos.py              #   entidade Cliente
│   ├── repositorio.py          #   contrato RepositorioClientes + implementações (memória e SQLite)
│   ├── servico.py              #   ClienteService: regras de negócio do CRUD
│   └── validadores.py          #   validação e normalização de nome, CPF, e-mail e telefone
├── tests/                      # testes (escritos antes do código)
│   ├── test_modelos.py         #   regras de validação do Cliente
│   ├── test_repositorio.py     #   testes de contrato (rodam em memória e em SQLite)
│   ├── test_servico.py         #   regras do CRUD (inclui dublês com unittest.mock)
│   └── test_cli.py             #   linha de comando
├── docs/                       # documentação Sphinx (conf.py, index.rst, api.rst)
├── pyproject.toml              # metadados e configuração do pytest/coverage
├── requirements-dev.txt        # pytest, pytest-cov e sphinx
└── README.md
```

## Como o TDD foi aplicado

O desenvolvimento seguiu o ciclo **Red → Green → Refactor**, sempre com um teste novo antes do código:

1. **RED** – escrever um teste para o próximo comportamento e vê-lo **falhar**;
2. **GREEN** – escrever o mínimo de código para o teste passar;
3. **REFACTOR** – melhorar o código mantendo todos os testes verdes.

Cada etapa virou um commit, identificado no final da mensagem por `[RED]`, `[GREEN]` ou
`[REFACTOR]`. O projeto tem **26 ciclos RED/GREEN** e **4 refatorações**. Para ver a sequência:

```bash
git log --oneline --reverse
```

Exemplo (validação de CPF):

```text
test: CPF com todos os dígitos iguais é rejeitado [RED]
feat: rejeita CPF com todos os dígitos iguais [GREEN]
```

O relatório da atividade descreve a metodologia, as ferramentas e a evolução dos ciclos em detalhes.

## Autor

João Paulo Santos Luz Pereira — Ciência da Computação, UESC.
