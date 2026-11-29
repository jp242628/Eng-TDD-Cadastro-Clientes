class ValidacaoError(Exception):
    """Dado de cliente inválido."""


class ClienteDuplicadoError(Exception):
    """Já existe um cliente com o mesmo CPF."""


class ClienteNaoEncontradoError(Exception):
    """Não existe cliente com o identificador informado."""
