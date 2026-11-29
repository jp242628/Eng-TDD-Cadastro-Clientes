"""Exceções de negócio do cadastro de clientes."""


class ClienteError(Exception):
    """Erro de negócio do cadastro de clientes (classe base).

    Capturar esta classe permite tratar, em um único ponto, qualquer erro
    previsto pelo sistema (dados inválidos, CPF repetido ou cliente ausente).
    """


class ValidacaoError(ClienteError):
    """Dado de cliente inválido (nome, CPF, e-mail ou telefone)."""


class ClienteDuplicadoError(ClienteError):
    """Já existe um cliente cadastrado com o mesmo CPF."""


class ClienteNaoEncontradoError(ClienteError):
    """Não existe cliente com o identificador informado."""
