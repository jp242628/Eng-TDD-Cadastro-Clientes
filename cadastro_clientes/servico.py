from .modelos import Cliente


class ClienteService:
    def __init__(self, repositorio):
        self._repositorio = repositorio

    def cadastrar(self, nome, cpf, email, telefone=None):
        cliente = Cliente(nome=nome, cpf=cpf, email=email, telefone=telefone)
        return self._repositorio.adicionar(cliente)
