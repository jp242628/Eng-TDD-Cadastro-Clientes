"""Persistência dos clientes.

Define o contrato :class:`RepositorioClientes` e duas implementações:

* :class:`RepositorioMemoria` – guarda os clientes em um dicionário (útil em testes);
* :class:`RepositorioSQLite` – guarda os clientes em um banco SQLite (memória ou arquivo).

As duas cumprem o mesmo contrato e são verificadas pelos mesmos testes.
"""

import sqlite3
from abc import ABC, abstractmethod
from dataclasses import replace
from typing import Dict, List, Optional

from .excecoes import ClienteDuplicadoError, ClienteNaoEncontradoError
from .modelos import Cliente


class RepositorioClientes(ABC):
    """Contrato que toda implementação de repositório deve cumprir."""

    @abstractmethod
    def adicionar(self, cliente: Cliente) -> Cliente:
        """Salva um novo cliente e devolve uma cópia com o ``id`` atribuído.

        Args:
            cliente: Cliente ainda sem ``id``.

        Returns:
            O cliente salvo, com ``id`` sequencial (ids nunca são reaproveitados).

        Raises:
            ClienteDuplicadoError: Se já existir cliente com o mesmo CPF.
        """

    @abstractmethod
    def obter(self, id: int) -> Optional[Cliente]:
        """Busca um cliente pelo identificador.

        Args:
            id: Identificador do cliente.

        Returns:
            O cliente, ou ``None`` se não existir.
        """

    @abstractmethod
    def obter_por_cpf(self, cpf: str) -> Optional[Cliente]:
        """Busca um cliente pelo CPF (somente dígitos).

        Args:
            cpf: CPF normalizado, com 11 dígitos.

        Returns:
            O cliente, ou ``None`` se não existir.
        """

    @abstractmethod
    def listar(self) -> List[Cliente]:
        """Lista todos os clientes, em ordem de cadastro."""

    @abstractmethod
    def atualizar(self, cliente: Cliente) -> Cliente:
        """Substitui os dados de um cliente existente (identificado por ``cliente.id``).

        Args:
            cliente: Cliente com ``id`` e os novos dados.

        Returns:
            O cliente atualizado.

        Raises:
            ClienteNaoEncontradoError: Se não existir cliente com esse ``id``.
            ClienteDuplicadoError: Se o CPF já pertencer a outro cliente.
        """

    @abstractmethod
    def remover(self, id: int) -> None:
        """Apaga um cliente.

        Args:
            id: Identificador do cliente.

        Raises:
            ClienteNaoEncontradoError: Se não existir cliente com esse ``id``.
        """


class RepositorioMemoria(RepositorioClientes):
    """Repositório que guarda os clientes em memória.

    Os dados somem quando o objeto é descartado; por isso é usado nos testes.

    Example:
        >>> repo = RepositorioMemoria()
        >>> salvo = repo.adicionar(Cliente("Maria Silva", "529.982.247-25", "maria@exemplo.com"))
        >>> salvo.id
        1
        >>> repo.obter(1) == salvo
        True
    """

    def __init__(self) -> None:
        self._clientes: Dict[int, Cliente] = {}
        self._proximo_id = 1

    def adicionar(self, cliente: Cliente) -> Cliente:
        if self.obter_por_cpf(cliente.cpf) is not None:
            raise ClienteDuplicadoError(f"Já existe cliente com o CPF {cliente.cpf}.")
        salvo = replace(cliente, id=self._proximo_id)
        self._clientes[salvo.id] = salvo
        self._proximo_id += 1
        return salvo

    def obter(self, id: int) -> Optional[Cliente]:
        return self._clientes.get(id)

    def obter_por_cpf(self, cpf: str) -> Optional[Cliente]:
        return next((c for c in self._clientes.values() if c.cpf == cpf), None)

    def listar(self) -> List[Cliente]:
        return list(self._clientes.values())

    def atualizar(self, cliente: Cliente) -> Cliente:
        if cliente.id not in self._clientes:
            raise ClienteNaoEncontradoError(f"Cliente {cliente.id} não encontrado.")
        outro = self.obter_por_cpf(cliente.cpf)
        if outro is not None and outro.id != cliente.id:
            raise ClienteDuplicadoError(f"Já existe cliente com o CPF {cliente.cpf}.")
        self._clientes[cliente.id] = cliente
        return cliente

    def remover(self, id: int) -> None:
        if id not in self._clientes:
            raise ClienteNaoEncontradoError(f"Cliente {id} não encontrado.")
        del self._clientes[id]


class RepositorioSQLite(RepositorioClientes):
    """Repositório que guarda os clientes em um banco SQLite.

    A tabela ``clientes`` é criada automaticamente. O CPF é ``UNIQUE`` e o ``id``
    usa ``AUTOINCREMENT``, de modo que identificadores removidos não são reutilizados.

    Args:
        caminho: Arquivo do banco, ou ``":memory:"`` para um banco temporário.

    Example:
        >>> repo = RepositorioSQLite(":memory:")
        >>> repo.adicionar(Cliente("Maria Silva", "529.982.247-25", "maria@exemplo.com")).id
        1
        >>> repo.fechar()
    """

    def __init__(self, caminho: str = ":memory:") -> None:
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

    def fechar(self) -> None:
        """Fecha a conexão com o banco."""
        self._conexao.close()

    @staticmethod
    def _para_cliente(linha: sqlite3.Row) -> Cliente:
        return Cliente(**dict(linha))

    def adicionar(self, cliente: Cliente) -> Cliente:
        try:
            with self._conexao:
                cursor = self._conexao.execute(
                    "INSERT INTO clientes (nome, cpf, email, telefone) VALUES (?, ?, ?, ?)",
                    (cliente.nome, cliente.cpf, cliente.email, cliente.telefone),
                )
        except sqlite3.IntegrityError:
            raise ClienteDuplicadoError(f"Já existe cliente com o CPF {cliente.cpf}.") from None
        return replace(cliente, id=cursor.lastrowid)

    def obter(self, id: int) -> Optional[Cliente]:
        linha = self._conexao.execute("SELECT * FROM clientes WHERE id = ?", (id,)).fetchone()
        return self._para_cliente(linha) if linha else None

    def obter_por_cpf(self, cpf: str) -> Optional[Cliente]:
        linha = self._conexao.execute("SELECT * FROM clientes WHERE cpf = ?", (cpf,)).fetchone()
        return self._para_cliente(linha) if linha else None

    def listar(self) -> List[Cliente]:
        linhas = self._conexao.execute("SELECT * FROM clientes ORDER BY id").fetchall()
        return [self._para_cliente(linha) for linha in linhas]

    def atualizar(self, cliente: Cliente) -> Cliente:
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

    def remover(self, id: int) -> None:
        with self._conexao:
            cursor = self._conexao.execute("DELETE FROM clientes WHERE id = ?", (id,))
        if cursor.rowcount == 0:
            raise ClienteNaoEncontradoError(f"Cliente {id} não encontrado.")
