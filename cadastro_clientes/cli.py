import argparse
import sys

from .excecoes import ClienteError
from .repositorio import RepositorioSQLite
from .servico import ClienteService


def _formatar_cpf(cpf):
    return f"{cpf[:3]}.{cpf[3:6]}.{cpf[6:9]}-{cpf[9:]}"


def _formatar_telefone(telefone):
    return f"({telefone[:2]}) {telefone[2:-4]}-{telefone[-4:]}"


def formatar_cliente(cliente):
    telefone = _formatar_telefone(cliente.telefone) if cliente.telefone else "-"
    return f"[{cliente.id}] {cliente.nome} | {_formatar_cpf(cliente.cpf)} | {cliente.email} | {telefone}"


def _adicionar(servico, args):
    cliente = servico.cadastrar(args.nome, args.cpf, args.email, args.telefone)
    print(f"Cliente cadastrado: {formatar_cliente(cliente)}")
    return 0


def _listar(servico, args):
    clientes = servico.listar(nome_contem=args.nome)
    if not clientes:
        print("Nenhum cliente encontrado.")
    for cliente in clientes:
        print(formatar_cliente(cliente))
    return 0


def _buscar(servico, args):
    print(formatar_cliente(servico.buscar(args.id)))
    return 0


def _atualizar(servico, args):
    cliente = servico.atualizar(args.id, nome=args.nome, cpf=args.cpf, email=args.email, telefone=args.telefone)
    print(f"Cliente atualizado: {formatar_cliente(cliente)}")
    return 0


def _remover(servico, args):
    servico.remover(args.id)
    print(f"Cliente {args.id} removido.")
    return 0


def construir_parser():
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


def main(argv=None):
    args = construir_parser().parse_args(argv)
    repositorio = RepositorioSQLite(args.db)
    try:
        return args.executar(ClienteService(repositorio), args)
    except ClienteError as erro:
        print(f"Erro: {erro}", file=sys.stderr)
        return 1
    finally:
        repositorio.fechar()
