"""Entidade do domínio: o cliente."""

from dataclasses import dataclass
from typing import Optional

from .validadores import validar_cpf, validar_email, validar_nome, validar_telefone


@dataclass(frozen=True)
class Cliente:
    """Cliente do cadastro.

    A classe é imutável (``frozen``): os dados são validados e normalizados uma
    única vez, na criação. Para "alterar" um cliente, crie uma cópia com
    :func:`dataclasses.replace`, que também revalida os dados.

    Attributes:
        nome: Nome completo, sem espaços nas pontas (mínimo de 2 caracteres).
        cpf: CPF válido, somente com os 11 dígitos.
        email: E-mail em minúsculas.
        telefone: Telefone com DDD (10 ou 11 dígitos) ou ``None``.
        id: Identificador atribuído pelo repositório (``None`` antes de salvar).

    Raises:
        ValidacaoError: Se algum campo for inválido.

    Example:
        >>> c = Cliente(nome=" Maria Silva ", cpf="529.982.247-25", email="Maria@Exemplo.com")
        >>> (c.nome, c.cpf, c.email, c.telefone, c.id)
        ('Maria Silva', '52998224725', 'maria@exemplo.com', None, None)
    """

    nome: str
    cpf: str
    email: str
    telefone: Optional[str] = None
    id: Optional[int] = None

    def __post_init__(self) -> None:
        """Valida e normaliza os campos logo após a criação."""
        object.__setattr__(self, "nome", validar_nome(self.nome))
        object.__setattr__(self, "cpf", validar_cpf(self.cpf))
        object.__setattr__(self, "email", validar_email(self.email))
        object.__setattr__(self, "telefone", validar_telefone(self.telefone))
