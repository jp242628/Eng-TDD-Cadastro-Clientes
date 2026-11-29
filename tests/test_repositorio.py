from dataclasses import replace

import pytest

from cadastro_clientes.excecoes import ClienteDuplicadoError, ClienteNaoEncontradoError
from cadastro_clientes.modelos import Cliente
from cadastro_clientes.repositorio import RepositorioMemoria, RepositorioSQLite

CPF_A = "529.982.247-25"
CPF_B = "111.444.777-35"
CPF_C = "168.995.350-09"


@pytest.fixture(params=["memoria", "sqlite"])
def repo(request):
    if request.param == "memoria":
        yield RepositorioMemoria()
    else:
        repositorio = RepositorioSQLite(":memory:")
        yield repositorio
        repositorio.fechar()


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


def test_atualizar_substitui_os_dados_mantendo_o_id(repo):
    salvo = repo.adicionar(novo_cliente())

    alterado = repo.atualizar(replace(salvo, nome="Maria Souza"))

    assert alterado.id == salvo.id
    assert repo.obter(salvo.id).nome == "Maria Souza"


def test_atualizar_cliente_inexistente_levanta_erro(repo):
    with pytest.raises(ClienteNaoEncontradoError):
        repo.atualizar(replace(novo_cliente(), id=999))


def test_atualizar_para_cpf_de_outro_cliente_levanta_erro(repo):
    repo.adicionar(novo_cliente(CPF_A))
    segundo = repo.adicionar(novo_cliente(CPF_B, nome="João Souza"))

    with pytest.raises(ClienteDuplicadoError):
        repo.atualizar(replace(segundo, cpf=CPF_A))


def test_remover_apaga_o_cliente(repo):
    salvo = repo.adicionar(novo_cliente())

    repo.remover(salvo.id)

    assert repo.obter(salvo.id) is None


def test_remover_cliente_inexistente_levanta_erro(repo):
    with pytest.raises(ClienteNaoEncontradoError):
        repo.remover(999)


def test_ids_nao_sao_reaproveitados_apos_remocao(repo):
    primeiro = repo.adicionar(novo_cliente(CPF_A))
    repo.remover(primeiro.id)

    segundo = repo.adicionar(novo_cliente(CPF_B, nome="João Souza"))

    assert segundo.id == 2


def test_sqlite_persiste_os_dados_em_arquivo(tmp_path):
    arquivo = str(tmp_path / "clientes.db")
    primeiro = RepositorioSQLite(arquivo)
    salvo = primeiro.adicionar(novo_cliente())
    primeiro.fechar()

    segundo = RepositorioSQLite(arquivo)
    try:
        assert segundo.obter(salvo.id) == salvo
    finally:
        segundo.fechar()
