import re
from dataclasses import dataclass
from typing import Optional

from .excecoes import ValidacaoError


def _digito_verificador(digitos):
    pesos = range(len(digitos) + 1, 1, -1)
    soma = sum(int(d) * p for d, p in zip(digitos, pesos))
    resto = (soma * 10) % 11
    return 0 if resto == 10 else resto


def _cpf_valido(cpf):
    if len(set(cpf)) == 1:
        return False
    d1 = _digito_verificador(cpf[:9])
    d2 = _digito_verificador(cpf[:9] + str(d1))
    return cpf[9:] == f"{d1}{d2}"


@dataclass(frozen=True)
class Cliente:
    nome: str
    cpf: str
    email: str
    telefone: Optional[str] = None
    id: Optional[int] = None

    def __post_init__(self):
        nome = self.nome.strip()
        if len(nome) < 2:
            raise ValidacaoError("O nome deve ter ao menos 2 caracteres.")
        object.__setattr__(self, "nome", nome)
        cpf = re.sub(r"\D", "", self.cpf)
        if len(cpf) != 11:
            raise ValidacaoError("O CPF deve ter 11 dígitos.")
        if not _cpf_valido(cpf):
            raise ValidacaoError("O CPF é inválido.")
        object.__setattr__(self, "cpf", cpf)
        email = self.email.strip().lower()
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            raise ValidacaoError("O e-mail é inválido.")
        object.__setattr__(self, "email", email)
        telefone = self.telefone
        if telefone is not None:
            if telefone.strip() == "":
                telefone = None
            else:
                telefone = re.sub(r"\D", "", telefone)
                if len(telefone) not in (10, 11):
                    raise ValidacaoError("O telefone deve ter 10 ou 11 dígitos (DDD + número).")
        object.__setattr__(self, "telefone", telefone)
