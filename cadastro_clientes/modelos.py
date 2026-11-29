import re
from dataclasses import dataclass
from typing import Optional

from .excecoes import ValidacaoError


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
        object.__setattr__(self, "cpf", cpf)
        object.__setattr__(self, "email", self.email.strip().lower())
