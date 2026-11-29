import sqlite3
from abc import ABC, abstractmethod
from dataclasses import replace
from typing import Dict, List, Optional

from .excecoes import ClienteDuplicadoError, ClienteNaoEncontradoError
from .modelos import Cliente


class RepositorioClientes(ABC):
    """Contrato que toda implementação de repositório deve cumprir."""

    @abstractmethod
    def adicionar(self, cliente: Cliente) -> Cliente: ...

    @abstractmethod
    def obter(self, id: int) -> Optional[Cliente]: ...

    @abstractmethod
    def obter_por_cpf(self, cpf: str) -> Optional[Cliente]: ...

    @abstractmethod
    def listar(self) -> List[Cliente]: ...

    @abstractmethod
    def atualizar(self, cliente: Cliente) -> Cliente: ...

    @abstractmethod
    def remover(self, id: int) -> None: ...


class RepositorioMemoria(RepositorioClientes):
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

    def atualizar(self, cliente):
        if cliente.id not in self._clientes:
            raise ClienteNaoEncontradoError(f"Cliente {cliente.id} não encontrado.")
        outro = self.obter_por_cpf(cliente.cpf)
        if outro is not None and outro.id != cliente.id:
            raise ClienteDuplicadoError(f"Já existe cliente com o CPF {cliente.cpf}.")
        self._clientes[cliente.id] = cliente
        return cliente

    def remover(self, id):
        if id not in self._clientes:
            raise ClienteNaoEncontradoError(f"Cliente {id} não encontrado.")
        del self._clientes[id]


class RepositorioSQLite(RepositorioClientes):
    def __init__(self, caminho=":memory:"):
        self._conexao = sqlite3.connect(caminho)
        self._conexao.row_factory = sqlite3.Row
        self._conexao.execute(
            "CREATE TABLE IF NOT EXISTS clientes ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, "
            "nome TEXT NOT NULL, "
            "cpf TEXT NOT NULL UNIQUE, "
            "email TEXT NOT NULL, "
            "telefone TEXT)"
        )

    def fechar(self):
        self._conexao.close()

    @staticmethod
    def _para_cliente(linha):
        return Cliente(**dict(linha))

    def adicionar(self, cliente):
        try:
            with self._conexao:
                cursor = self._conexao.execute(
                    "INSERT INTO clientes (nome, cpf, email, telefone) VALUES (?, ?, ?, ?)",
                    (cliente.nome, cliente.cpf, cliente.email, cliente.telefone),
                )
        except sqlite3.IntegrityError:
            raise ClienteDuplicadoError(f"Já existe cliente com o CPF {cliente.cpf}.") from None
        return replace(cliente, id=cursor.lastrowid)

    def obter(self, id):
        linha = self._conexao.execute("SELECT * FROM clientes WHERE id = ?", (id,)).fetchone()
        return self._para_cliente(linha) if linha else None

    def obter_por_cpf(self, cpf):
        linha = self._conexao.execute("SELECT * FROM clientes WHERE cpf = ?", (cpf,)).fetchone()
        return self._para_cliente(linha) if linha else None

    def listar(self):
        linhas = self._conexao.execute("SELECT * FROM clientes ORDER BY id").fetchall()
        return [self._para_cliente(linha) for linha in linhas]

    def atualizar(self, cliente):
        try:
            with self._conexao:
                cursor = self._conexao.execute(
                    "UPDATE clientes SET nome = ?, cpf = ?, email = ?, telefone = ? WHERE id = ?",
                    (cliente.nome, cliente.cpf, cliente.email, cliente.telefone, cliente.id),
                )
        except sqlite3.IntegrityError:
            raise ClienteDuplicadoError(f"Já existe cliente com o CPF {cliente.cpf}.") from None
        if cursor.rowcount == 0:
            raise ClienteNaoEncontradoError(f"Cliente {cliente.id} não encontrado.")
        return cliente

    def remover(self, id):
        with self._conexao:
            cursor = self._conexao.execute("DELETE FROM clientes WHERE id = ?", (id,))
        if cursor.rowcount == 0:
            raise ClienteNaoEncontradoError(f"Cliente {id} não encontrado.")
