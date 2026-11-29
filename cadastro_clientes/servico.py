"""Regras de negócio do CRUD de clientes."""

from dataclasses import replace
from typing import List, Optional

from .excecoes import ClienteDuplicadoError, ClienteNaoEncontradoError
from .modelos import Cliente
from .repositorio import RepositorioClientes


class ClienteService:
    """Casos de uso do cadastro de clientes.

    O serviço aplica as regras de negócio (por exemplo, CPF único) e delega a
    persistência a um :class:`~cadastro_clientes.repositorio.RepositorioClientes`
    recebido no construtor (injeção de dependência). Isso permite trocar o banco
    e testar o serviço com dublês.

    Args:
        repositorio: Onde os clientes são guardados.

    Example:
        >>> from cadastro_clientes.repositorio import RepositorioMemoria
        >>> servico = ClienteService(RepositorioMemoria())
        >>> maria = servico.cadastrar("Maria Silva", "529.982.247-25", "maria@exemplo.com")
        >>> maria.id
        1
        >>> servico.atualizar(maria.id, nome="Maria Souza").nome
        'Maria Souza'
        >>> [c.nome for c in servico.listar()]
        ['Maria Souza']
        >>> servico.remover(maria.id)
    """

    def __init__(self, repositorio: RepositorioClientes) -> None:
        self._repositorio = repositorio

    def cadastrar(self, nome: str, cpf: str, email: str, telefone: Optional[str] = None) -> Cliente:
        """Cadastra um novo cliente (Create).

        Args:
            nome: Nome completo.
            cpf: CPF, com ou sem máscara.
            email: E-mail.
            telefone: Telefone com DDD (opcional).

        Returns:
            O cliente salvo, já com ``id``.

        Raises:
            ValidacaoError: Se algum dado for inválido.
            ClienteDuplicadoError: Se já existir cliente com o mesmo CPF.
        """
        cliente = Cliente(nome=nome, cpf=cpf, email=email, telefone=telefone)
        self._garantir_cpf_livre(cliente.cpf)
        return self._repositorio.adicionar(cliente)

    def buscar(self, id: int) -> Cliente:
        """Busca um cliente pelo identificador (Read).

        Args:
            id: Identificador do cliente.

        Returns:
            O cliente encontrado.

        Raises:
            ClienteNaoEncontradoError: Se não existir cliente com esse ``id``.
        """
        cliente = self._repositorio.obter(id)
        if cliente is None:
            raise ClienteNaoEncontradoError(f"Cliente {id} não encontrado.")
        return cliente

    def listar(self, nome_contem: Optional[str] = None) -> List[Cliente]:
        """Lista os clientes ordenados por nome (Read).

        Args:
            nome_contem: Se informado, devolve só os clientes cujo nome contém
                este trecho (sem diferenciar maiúsculas de minúsculas).

        Returns:
            Lista de clientes, em ordem alfabética de nome.
        """
        clientes = self._repositorio.listar()
        if nome_contem:
            trecho = nome_contem.lower()
            clientes = [c for c in clientes if trecho in c.nome.lower()]
        return sorted(clientes, key=lambda c: c.nome.lower())

    def atualizar(
        self,
        id: int,
        *,
        nome: Optional[str] = None,
        cpf: Optional[str] = None,
        email: Optional[str] = None,
        telefone: Optional[str] = None,
    ) -> Cliente:
        """Atualiza apenas os campos informados (Update).

        Campos omitidos (``None``) são mantidos. Para apagar o telefone, passe
        uma string vazia (``telefone=""``).

        Args:
            id: Identificador do cliente.
            nome: Novo nome.
            cpf: Novo CPF.
            email: Novo e-mail.
            telefone: Novo telefone (``""`` remove o telefone).

        Returns:
            O cliente atualizado.

        Raises:
            ClienteNaoEncontradoError: Se não existir cliente com esse ``id``.
            ValidacaoError: Se algum dado novo for inválido (nada é alterado).
            ClienteDuplicadoError: Se o novo CPF já pertencer a outro cliente.
        """
        atual = self.buscar(id)
        alteracoes = {"nome": nome, "cpf": cpf, "email": email, "telefone": telefone}
        novo = replace(atual, **{campo: valor for campo, valor in alteracoes.items() if valor is not None})
        self._garantir_cpf_livre(novo.cpf, ignorar_id=id)
        return self._repositorio.atualizar(novo)

    def remover(self, id: int) -> None:
        """Remove um cliente (Delete).

        Args:
            id: Identificador do cliente.

        Raises:
            ClienteNaoEncontradoError: Se não existir cliente com esse ``id``.
        """
        self._repositorio.remover(id)

    def _garantir_cpf_livre(self, cpf: str, ignorar_id: Optional[int] = None) -> None:
        """Levanta :class:`ClienteDuplicadoError` se outro cliente já usa o CPF."""
        existente = self._repositorio.obter_por_cpf(cpf)
        if existente is not None and existente.id != ignorar_id:
            raise ClienteDuplicadoError(f"Já existe cliente com o CPF {cpf}.")
