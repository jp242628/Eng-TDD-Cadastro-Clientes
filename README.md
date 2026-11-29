# Cadastro de Clientes

Aplicação CRUD para cadastro de clientes em Python, desenvolvida com **TDD**
(Test-Driven Development) como atividade da disciplina de Engenharia de
Software do curso de Ciência da Computação da UESC.

O projeto permite cadastrar, consultar, atualizar e remover clientes, validar
os dados e persistir as informações em SQLite. A aplicação pode ser utilizada
pela linha de comando ou importada como biblioteca.

## Funcionalidades

- Cadastro de clientes com nome, CPF, e-mail e telefone
- Consulta de um cliente pelo identificador
- Listagem em ordem alfabética, com filtro opcional por nome
- Atualização parcial dos dados
- Exclusão de clientes
- Persistência em banco SQLite
- Validação de CPF, e-mail, nome e telefone
- Interface por linha de comando

## Regras de negócio

| Campo | Regra |
|---|---|
| Nome | Obrigatório e com pelo menos 2 caracteres; espaços nas extremidades são removidos |
| CPF | Obrigatório, com 11 dígitos e dígitos verificadores válidos; aceito com ou sem máscara e único no cadastro |
| E-mail | Obrigatório, no formato `usuario@dominio.ext`; armazenado em letras minúsculas |
| Telefone | Opcional; deve conter DDD e 10 ou 11 dígitos; armazenado somente com números |

Dados inválidos, CPFs duplicados e clientes inexistentes geram uma mensagem
`Erro: ...` no terminal e encerram o comando com código de saída `1`.

## Tecnologias

- Python 3.9 ou superior
- SQLite por meio do módulo `sqlite3`
- `argparse` para a interface de linha de comando
- `pytest` e `pytest-cov` para testes e cobertura
- Sphinx para a documentação da API

## Instalação

### 1. Clonar o projeto

```bash
git clone https://github.com/jp242628/Eng-TDD-Cadastro-Clientes.git
cd Eng-TDD-Cadastro-Clientes
```

### 2. Criar e ativar o ambiente virtual

**Windows (PowerShell):**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**Linux/macOS:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Instalar as dependências de desenvolvimento

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
```

Para instalar o projeto como comando de terminal, execute:

```bash
python -m pip install -e .
```

## Uso pela linha de comando

O banco padrão é o arquivo `clientes.db` criado na pasta atual. Para usar outro
caminho, utilize `--db` antes do comando.

```bash
# Inserir
python -m cadastro_clientes adicionar --nome "Maria Silva" --cpf 529.982.247-25 --email maria@exemplo.com --telefone "(73) 99999-8888"

# Listar
python -m cadastro_clientes listar

# Filtrar por nome
python -m cadastro_clientes listar --nome "Maria"

# Buscar pelo ID
python -m cadastro_clientes buscar 1

# Atualizar apenas os campos informados
python -m cadastro_clientes atualizar 1 --email nova@exemplo.com

# Remover o telefone
python -m cadastro_clientes atualizar 1 --telefone ""

# Remover um cliente
python -m cadastro_clientes remover 1
```

Depois de instalar o projeto com `pip install -e .`, o comando `clientes`
também pode ser usado:

```bash
clientes adicionar --nome "Maria Silva" --cpf 529.982.247-25 --email maria@exemplo.com
clientes listar
clientes --help
```

Exemplo de saída:

```text
Cliente cadastrado: [1] Maria Silva | 529.982.247-25 | maria@exemplo.com | -
```

## Uso como biblioteca

```python
from cadastro_clientes.repositorio import RepositorioSQLite
from cadastro_clientes.servico import ClienteService

repositorio = RepositorioSQLite("clientes.db")
servico = ClienteService(repositorio)

cliente = servico.cadastrar(
    "Maria Silva",
    "529.982.247-25",
    "maria@exemplo.com",
)

print(servico.listar())
repositorio.fechar()
```

Para testes isolados, o projeto também oferece o repositório em memória:

```python
from cadastro_clientes.repositorio import RepositorioMemoria
from cadastro_clientes.servico import ClienteService

servico = ClienteService(RepositorioMemoria())
```

## Testes

Executar todos os testes e doctests:

```bash
python -m pytest
```

Executar com cobertura no terminal:

```bash
python -m pytest --cov=cadastro_clientes --cov-report=term-missing
```

Gerar relatório HTML de cobertura:

```bash
python -m pytest --cov=cadastro_clientes --cov-report=html
```

O relatório HTML fica em `htmlcov/index.html`.

Resultado atual: **93 testes aprovados**, com cobertura total de **98%** dos
módulos contabilizados pelo relatório.

## Documentação

Gerar a documentação HTML com Sphinx:

```bash
python -m sphinx -b html docs docs/_build/html
```

No Windows, também é possível utilizar:

```powershell
docs\make.bat html
```

Abra `docs/_build/html/index.html` no navegador para consultar a referência da
API gerada a partir das docstrings.

## Estrutura do projeto

```text
Eng-TDD-Cadastro-Clientes/
├── cadastro_clientes/
│   ├── __main__.py       # Entrada de python -m cadastro_clientes
│   ├── cli.py            # Interface de linha de comando
│   ├── excecoes.py       # Exceções de negócio
│   ├── modelos.py        # Entidade Cliente
│   ├── repositorio.py    # Contratos e implementações de persistência
│   ├── servico.py        # Regras de negócio do CRUD
│   └── validadores.py    # Validação e normalização dos dados
├── docs/                 # Configuração e páginas do Sphinx
├── tests/                # Testes automatizados
├── pyproject.toml        # Metadados e configurações do projeto
├── requirements-dev.txt  # Dependências de desenvolvimento
└── README.md
```

## Desenvolvimento com TDD

O projeto foi desenvolvido pelo ciclo **Red → Green → Refactor**:

1. Escrever um teste para o próximo comportamento e confirmar que ele falha.
2. Implementar o mínimo necessário para o teste passar.
3. Refatorar sem alterar o comportamento e manter todos os testes verdes.

Os commits históricos identificam essas etapas com os marcadores `[RED]`,
`[GREEN]` e `[REFACTOR]`. Para visualizar a sequência:

```bash
git log --oneline --reverse
```

## Autor

João Paulo Santos Luz Pereira  
Ciência da Computação — Universidade Estadual de Santa Cruz (UESC)
