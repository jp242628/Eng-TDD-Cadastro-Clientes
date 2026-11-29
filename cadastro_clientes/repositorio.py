from dataclasses import replace
from typing import Dict

from .excecoes import ClienteDuplicadoError
from .modelos import Cliente


class RepositorioMemoria:
    def __init__(self):
        self._clientes: Dict[int, Cliente] = {}
        self._proximo_id = 1

    def adicionar(self, cliente):
        if self.obter_por_cpf(cliente.cpf) is not None:
            raise ClienteDuplicadoError(f"Já existe cliente com o CPF {cliente.cpf}.")
        salvo = replace(cliente, id=self._proximo_id)
        self._clientes[salvo.id] = salvo
        self._proximo_id += 1
        return salvo

    def obter(self, id):
        return self._clientes.get(id)

    def obter_por_cpf(self, cpf):
        return next((c for c in self._clientes.values() if c.cpf == cpf), None)

    def listar(self):
        return list(self._clientes.values())
