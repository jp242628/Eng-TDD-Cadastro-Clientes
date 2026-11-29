from dataclasses import replace
from typing import Dict

from .modelos import Cliente


class RepositorioMemoria:
    def __init__(self):
        self._clientes: Dict[int, Cliente] = {}
        self._proximo_id = 1

    def adicionar(self, cliente):
        salvo = replace(cliente, id=self._proximo_id)
        self._clientes[salvo.id] = salvo
        self._proximo_id += 1
        return salvo

    def obter(self, id):
        return self._clientes.get(id)
