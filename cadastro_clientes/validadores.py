import re
from typing import Optional

from .excecoes import ValidacaoError

_PADRAO_EMAIL = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")


def validar_nome(valor: str) -> str:
    nome = valor.strip()
    if len(nome) < 2:
        raise ValidacaoError("O nome deve ter ao menos 2 caracteres.")
    return nome


def _digito_verificador(digitos: str) -> int:
    pesos = range(len(digitos) + 1, 1, -1)
    soma = sum(int(d) * p for d, p in zip(digitos, pesos))
    resto = (soma * 10) % 11
    return 0 if resto == 10 else resto


def _cpf_valido(cpf: str) -> bool:
    if len(set(cpf)) == 1:
        return False
    d1 = _digito_verificador(cpf[:9])
    d2 = _digito_verificador(cpf[:9] + str(d1))
    return cpf[9:] == f"{d1}{d2}"


def validar_cpf(valor: str) -> str:
    cpf = re.sub(r"\D", "", valor)
    if len(cpf) != 11:
        raise ValidacaoError("O CPF deve ter 11 dígitos.")
    if not _cpf_valido(cpf):
        raise ValidacaoError("O CPF é inválido.")
    return cpf


def validar_email(valor: str) -> str:
    email = valor.strip().lower()
    if not _PADRAO_EMAIL.fullmatch(email):
        raise ValidacaoError("O e-mail é inválido.")
    return email


def validar_telefone(valor: Optional[str]) -> Optional[str]:
    if valor is None or valor.strip() == "":
        return None
    telefone = re.sub(r"\D", "", valor)
    if len(telefone) not in (10, 11):
        raise ValidacaoError("O telefone deve ter 10 ou 11 dígitos (DDD + número).")
    return telefone
