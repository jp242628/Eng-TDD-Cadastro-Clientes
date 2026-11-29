from dataclasses import replace

from .excecoes import ClienteDuplicadoError, ClienteNaoEncontradoError
from .modelos import Cliente


class ClienteService:
    def __init__(self, repositorio):
        self._repositorio = repositorio

    def cadastrar(self, nome, cpf, email, telefone=None):
        cliente = Cliente(nome=nome, cpf=cpf, email=email, telefone=telefone)
        if self._repositorio.obter_por_cpf(cliente.cpf) is not None:
            raise ClienteDuplicadoError(f"Já existe cliente com o CPF {cliente.cpf}.")
        return self._repositorio.adicionar(cliente)

    def buscar(self, id):
        cliente = self._repositorio.obter(id)
        if cliente is None:
            raise ClienteNaoEncontradoError(f"Cliente {id} não encontrado.")
        return cliente

    def listar(self, nome_contem=None):
        clientes = self._repositorio.listar()
        if nome_contem:
            trecho = nome_contem.lower()
            clientes = [c for c in clientes if trecho in c.nome.lower()]
        return sorted(clientes, key=lambda c: c.nome.lower())

    def atualizar(self, id, *, nome=None, cpf=None, email=None, telefone=None):
        atual = self.buscar(id)
        alteracoes = {"nome": nome, "cpf": cpf, "email": email, "telefone": telefone}
        novo = replace(atual, **{campo: valor for campo, valor in alteracoes.items() if valor is not None})
        existente = self._repositorio.obter_por_cpf(novo.cpf)
        if existente is not None and existente.id != id:
            raise ClienteDuplicadoError(f"Já existe cliente com o CPF {novo.cpf}.")
        return self._repositorio.atualizar(novo)

    def remover(self, id):
        self._repositorio.remover(id)
