from dataclasses import dataclass
from typing import Optional

from .validadores import validar_cpf, validar_email, validar_nome, validar_telefone


@dataclass(frozen=True)
class Cliente:
    nome: str
    cpf: str
    email: str
    telefone: Optional[str] = None
    id: Optional[int] = None

    def __post_init__(self):
        object.__setattr__(self, "nome", validar_nome(self.nome))
        object.__setattr__(self, "cpf", validar_cpf(self.cpf))
        object.__setattr__(self, "email", validar_email(self.email))
        object.__setattr__(self, "telefone", validar_telefone(self.telefone))
