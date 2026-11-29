from dataclasses import replace

from .excecoes import ClienteDuplicadoError, ClienteNaoEncontradoError
from .modelos import Cliente


class ClienteService:
    def __init__(self, repositorio):
        self._repositorio = repositorio

    def cadastrar(self, nome, cpf, email, telefone=None):
        cliente = Cliente(nome=nome, cpf=cpf, email=email, telefone=telefone)
        self._garantir_cpf_livre(cliente.cpf)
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
        self._garantir_cpf_livre(novo.cpf, ignorar_id=id)
        return self._repositorio.atualizar(novo)

    def remover(self, id):
        self._repositorio.remover(id)

    def _garantir_cpf_livre(self, cpf, ignorar_id=None):
        existente = self._repositorio.obter_por_cpf(cpf)
        if existente is not None and existente.id != ignorar_id:
            raise ClienteDuplicadoError(f"Já existe cliente com o CPF {cpf}.")
