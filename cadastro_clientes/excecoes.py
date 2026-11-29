class ValidacaoError(Exception):
    """Dado de cliente inválido."""


class ClienteDuplicadoError(Exception):
    """Já existe um cliente com o mesmo CPF."""
