from unittest.mock import Mock

import pytest

from cadastro_clientes.excecoes import ClienteDuplicadoError, ClienteNaoEncontradoError, ValidacaoError
from cadastro_clientes.repositorio import RepositorioMemoria
from cadastro_clientes.servico import ClienteService

CPF_A = "529.982.247-25"
CPF_B = "111.444.777-35"
CPF_C = "168.995.350-09"


@pytest.fixture
def servico():
    return ClienteService(RepositorioMemoria())


def test_cadastrar_devolve_cliente_com_id_e_dados_normalizados(servico):
    cliente = servico.cadastrar("  Maria Silva ", CPF_A, "Maria@Exemplo.com", "(73) 99999-8888")

    assert cliente.id == 1
    assert cliente.nome == "Maria Silva"
    assert cliente.cpf == "52998224725"
    assert cliente.email == "maria@exemplo.com"
    assert cliente.telefone == "73999998888"


def test_cadastrar_com_dados_invalidos_propaga_erro_de_validacao(servico):
    with pytest.raises(ValidacaoError, match="CPF"):
        servico.cadastrar("Maria Silva", "111.111.111-11", "maria@exemplo.com")


def test_cadastrar_cpf_repetido_levanta_erro_sem_tentar_gravar():
    repositorio = Mock(wraps=RepositorioMemoria())  # "espião": registra as chamadas
    servico = ClienteService(repositorio)
    servico.cadastrar("Maria Silva", CPF_A, "maria@exemplo.com")
    repositorio.adicionar.reset_mock()

    with pytest.raises(ClienteDuplicadoError):
        servico.cadastrar("Outra Maria", CPF_A, "outra@exemplo.com")

    repositorio.adicionar.assert_not_called()


def test_buscar_devolve_o_cliente_pelo_id(servico):
    criado = servico.cadastrar("Maria Silva", CPF_A, "maria@exemplo.com")

    assert servico.buscar(criado.id) == criado


def test_buscar_inexistente_levanta_erro(servico):
    with pytest.raises(ClienteNaoEncontradoError):
        servico.buscar(42)
