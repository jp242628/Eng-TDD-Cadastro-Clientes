class ClienteError(Exception):
    """Erro de negócio do cadastro de clientes (classe base)."""


class ValidacaoError(ClienteError):
    """Dado de cliente inválido."""


class ClienteDuplicadoError(ClienteError):
    """Já existe um cliente com o mesmo CPF."""


class ClienteNaoEncontradoError(ClienteError):
    """Não existe cliente com o identificador informado."""
