"""Regras de validação e normalização dos dados de um cliente.

Cada função ``validar_*`` recebe o valor digitado pelo usuário e devolve o valor
já normalizado, ou levanta :class:`~cadastro_clientes.excecoes.ValidacaoError`.
"""

import re
from typing import Optional

from .excecoes import ValidacaoError

_PADRAO_EMAIL = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")


def validar_nome(valor: str) -> str:
    """Valida o nome e remove os espaços das pontas.

    Args:
        valor: Nome informado.

    Returns:
        Nome sem espaços no início e no fim.

    Raises:
        ValidacaoError: Se o nome tiver menos de 2 caracteres.

    Example:
        >>> validar_nome("  Maria Silva ")
        'Maria Silva'
    """
    nome = valor.strip()
    if len(nome) < 2:
        raise ValidacaoError("O nome deve ter ao menos 2 caracteres.")
    return nome


def _digito_verificador(digitos: str) -> int:
    """Calcula um dígito verificador do CPF (módulo 11).

    Os dígitos são multiplicados por pesos decrescentes (de ``len(digitos) + 1``
    até 2); o resultado de ``(soma * 10) % 11`` é o dígito, com 10 valendo 0.
    """
    pesos = range(len(digitos) + 1, 1, -1)
    soma = sum(int(d) * p for d, p in zip(digitos, pesos))
    resto = (soma * 10) % 11
    return 0 if resto == 10 else resto


def _cpf_valido(cpf: str) -> bool:
    """Indica se um CPF de 11 dígitos é válido (sequências repetidas não são)."""
    if len(set(cpf)) == 1:
        return False
    d1 = _digito_verificador(cpf[:9])
    d2 = _digito_verificador(cpf[:9] + str(d1))
    return cpf[9:] == f"{d1}{d2}"


def validar_cpf(valor: str) -> str:
    """Valida um CPF e devolve somente os dígitos.

    Aceita o CPF com ou sem máscara. Confere a quantidade de dígitos, os dois
    dígitos verificadores e rejeita sequências de dígitos repetidos.

    Args:
        valor: CPF informado (ex.: ``"529.982.247-25"``).

    Returns:
        CPF normalizado, com 11 dígitos.

    Raises:
        ValidacaoError: Se o CPF não tiver 11 dígitos ou for inválido.

    Example:
        >>> validar_cpf("529.982.247-25")
        '52998224725'
        >>> validar_cpf("111.111.111-11")
        Traceback (most recent call last):
            ...
        cadastro_clientes.excecoes.ValidacaoError: O CPF é inválido.
    """
    cpf = re.sub(r"\D", "", valor)
    if len(cpf) != 11:
        raise ValidacaoError("O CPF deve ter 11 dígitos.")
    if not _cpf_valido(cpf):
        raise ValidacaoError("O CPF é inválido.")
    return cpf


def validar_email(valor: str) -> str:
    """Valida o formato do e-mail e o converte para minúsculas.

    Args:
        valor: E-mail informado.

    Returns:
        E-mail sem espaços nas pontas e em minúsculas.

    Raises:
        ValidacaoError: Se o e-mail não tiver o formato ``usuario@dominio.ext``.

    Example:
        >>> validar_email("  Maria@Exemplo.com ")
        'maria@exemplo.com'
    """
    email = valor.strip().lower()
    if not _PADRAO_EMAIL.fullmatch(email):
        raise ValidacaoError("O e-mail é inválido.")
    return email


def validar_telefone(valor: Optional[str]) -> Optional[str]:
    """Valida o telefone (opcional) e devolve somente os dígitos.

    Args:
        valor: Telefone com DDD, com ou sem máscara; ``None`` ou texto em
            branco significam "sem telefone".

    Returns:
        Telefone com 10 ou 11 dígitos, ou ``None`` se não foi informado.

    Raises:
        ValidacaoError: Se o telefone não tiver 10 ou 11 dígitos.

    Example:
        >>> validar_telefone("(73) 99999-8888")
        '73999998888'
        >>> validar_telefone("   ") is None
        True
    """
    if valor is None or valor.strip() == "":
        return None
    telefone = re.sub(r"\D", "", valor)
    if len(telefone) not in (10, 11):
        raise ValidacaoError("O telefone deve ter 10 ou 11 dígitos (DDD + número).")
    return telefone
