"""Interface de linha de comando do cadastro de clientes.

Uso, a partir da raiz do projeto::

    python -m cadastro_clientes adicionar --nome "Maria Silva" --cpf 529.982.247-25 --email maria@exemplo.com
    python -m cadastro_clientes listar
    python -m cadastro_clientes buscar 1
    python -m cadastro_clientes atualizar 1 --email nova@exemplo.com
    python -m cadastro_clientes remover 1

Os dados ficam em um arquivo SQLite (``clientes.db`` por padrão; use ``--db`` para
escolher outro caminho). Erros de negócio são escritos na saída de erro e o
código de saída é 1.
"""

import argparse
import sys
from typing import List, Optional

from .excecoes import ClienteError
from .modelos import Cliente
from .repositorio import RepositorioSQLite
from .servico import ClienteService


def _formatar_cpf(cpf: str) -> str:
    """Aplica a máscara ``000.000.000-00`` a um CPF de 11 dígitos."""
    return f"{cpf[:3]}.{cpf[3:6]}.{cpf[6:9]}-{cpf[9:]}"


def _formatar_telefone(telefone: str) -> str:
    """Aplica a máscara ``(00) 00000-0000`` (celular) ou ``(00) 0000-0000`` (fixo)."""
    return f"({telefone[:2]}) {telefone[2:-4]}-{telefone[-4:]}"


def formatar_cliente(cliente: Cliente) -> str:
    """Resume um cliente em uma linha para exibição no terminal.

    Args:
        cliente: Cliente já salvo (com ``id``).

    Returns:
        Texto no formato ``[id] nome | cpf | e-mail | telefone`` (``-`` se não houver telefone).
    """
    telefone = _formatar_telefone(cliente.telefone) if cliente.telefone else "-"
    return f"[{cliente.id}] {cliente.nome} | {_formatar_cpf(cliente.cpf)} | {cliente.email} | {telefone}"


def _adicionar(servico: ClienteService, args: argparse.Namespace) -> int:
    cliente = servico.cadastrar(args.nome, args.cpf, args.email, args.telefone)
    print(f"Cliente cadastrado: {formatar_cliente(cliente)}")
    return 0


def _listar(servico: ClienteService, args: argparse.Namespace) -> int:
    clientes = servico.listar(nome_contem=args.nome)
    if not clientes:
        print("Nenhum cliente encontrado.")
    for cliente in clientes:
        print(formatar_cliente(cliente))
    return 0


def _buscar(servico: ClienteService, args: argparse.Namespace) -> int:
    print(formatar_cliente(servico.buscar(args.id)))
    return 0


def _atualizar(servico: ClienteService, args: argparse.Namespace) -> int:
    cliente = servico.atualizar(args.id, nome=args.nome, cpf=args.cpf, email=args.email, telefone=args.telefone)
    print(f"Cliente atualizado: {formatar_cliente(cliente)}")
    return 0


def _remover(servico: ClienteService, args: argparse.Namespace) -> int:
    servico.remover(args.id)
    print(f"Cliente {args.id} removido.")
    return 0


def construir_parser() -> argparse.ArgumentParser:
    """Monta o analisador de argumentos com os comandos do CRUD.

    Returns:
        Parser com os subcomandos ``adicionar``, ``listar``, ``buscar``,
        ``atualizar`` e ``remover``.
    """
    parser = argparse.ArgumentParser(prog="clientes", description="Cadastro de clientes (CRUD).")
    parser.add_argument("--db", default="clientes.db", help="caminho do banco SQLite (padrão: clientes.db)")
    comandos = parser.add_subparsers(dest="comando", required=True)

    adicionar = comandos.add_parser("adicionar", help="cadastra um novo cliente")
    adicionar.add_argument("--nome", required=True)
    adicionar.add_argument("--cpf", required=True)
    adicionar.add_argument("--email", required=True)
    adicionar.add_argument("--telefone")
    adicionar.set_defaults(executar=_adicionar)

    listar = comandos.add_parser("listar", help="lista os clientes (ordenados por nome)")
    listar.add_argument("--nome", help="mostra só clientes cujo nome contém este trecho")
    listar.set_defaults(executar=_listar)

    buscar = comandos.add_parser("buscar", help="mostra um cliente pelo id")
    buscar.add_argument("id", type=int)
    buscar.set_defaults(executar=_buscar)

    atualizar = comandos.add_parser("atualizar", help="altera dados de um cliente (use --telefone '' para limpar)")
    atualizar.add_argument("id", type=int)
    atualizar.add_argument("--nome")
    atualizar.add_argument("--cpf")
    atualizar.add_argument("--email")
    atualizar.add_argument("--telefone")
    atualizar.set_defaults(executar=_atualizar)

    remover = comandos.add_parser("remover", help="apaga um cliente pelo id")
    remover.add_argument("id", type=int)
    remover.set_defaults(executar=_remover)
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    """Ponto de entrada da linha de comando.

    Args:
        argv: Argumentos (sem o nome do programa). Se ``None``, usa ``sys.argv``.

    Returns:
        Código de saída: 0 em caso de sucesso e 1 se ocorrer um erro de negócio
        (a mensagem vai para a saída de erro). Argumentos inválidos fazem o
        :mod:`argparse` encerrar com código 2.
    """
    args = construir_parser().parse_args(argv)
    repositorio = RepositorioSQLite(args.db)
    try:
        return args.executar(ClienteService(repositorio), args)
    except ClienteError as erro:
        print(f"Erro: {erro}", file=sys.stderr)
        return 1
    finally:
        repositorio.fechar()
