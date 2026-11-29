import pytest

from cadastro_clientes.excecoes import ClienteDuplicadoError
from cadastro_clientes.modelos import Cliente
from cadastro_clientes.repositorio import RepositorioMemoria

CPF_A = "529.982.247-25"
CPF_B = "111.444.777-35"
CPF_C = "168.995.350-09"


@pytest.fixture(params=["memoria"])
def repo(request):
    return RepositorioMemoria()


def novo_cliente(cpf=CPF_A, **campos):
    dados = dict(nome="Maria Silva", email="maria@exemplo.com")
    dados.update(campos)
    return Cliente(cpf=cpf, **dados)


def test_adicionar_atribui_ids_sequenciais(repo):
    primeiro = repo.adicionar(novo_cliente(CPF_A))
    segundo = repo.adicionar(novo_cliente(CPF_B, nome="João Souza"))

    assert (primeiro.id, segundo.id) == (1, 2)


def test_obter_devolve_o_cliente_salvo(repo):
    salvo = repo.adicionar(novo_cliente())

    assert repo.obter(salvo.id) == salvo


def test_obter_inexistente_devolve_none(repo):
    assert repo.obter(999) is None


def test_obter_por_cpf_encontra_o_cliente_pelo_cpf_normalizado(repo):
    salvo = repo.adicionar(novo_cliente())

    assert repo.obter_por_cpf("52998224725") == salvo
    assert repo.obter_por_cpf("11144477735") is None


def test_listar_devolve_os_clientes_em_ordem_de_cadastro(repo):
    a = repo.adicionar(novo_cliente(CPF_A))
    b = repo.adicionar(novo_cliente(CPF_B, nome="João Souza"))

    assert repo.listar() == [a, b]


def test_adicionar_com_cpf_ja_cadastrado_levanta_erro(repo):
    repo.adicionar(novo_cliente())

    with pytest.raises(ClienteDuplicadoError):
        repo.adicionar(novo_cliente(email="outro@exemplo.com"))
