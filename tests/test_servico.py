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


def test_listar_ordena_por_nome_sem_diferenciar_maiusculas(servico):
    servico.cadastrar("zeca Lima", CPF_B, "zeca@exemplo.com")
    servico.cadastrar("Ana Costa", CPF_A, "ana@exemplo.com")
    servico.cadastrar("bruno Dias", CPF_C, "bruno@exemplo.com")

    assert [c.nome for c in servico.listar()] == ["Ana Costa", "bruno Dias", "zeca Lima"]


def test_listar_filtra_por_trecho_do_nome(servico):
    servico.cadastrar("Pedro Silveira", CPF_B, "pedro@exemplo.com")
    servico.cadastrar("Maria Silva", CPF_A, "maria@exemplo.com")
    servico.cadastrar("João Souza", CPF_C, "joao@exemplo.com")

    assert [c.nome for c in servico.listar(nome_contem="SIL")] == ["Maria Silva", "Pedro Silveira"]


def test_atualizar_altera_apenas_os_campos_informados(servico):
    criado = servico.cadastrar("Maria Silva", CPF_A, "maria@exemplo.com", "73999998888")

    atualizado = servico.atualizar(criado.id, email="Nova@Exemplo.com")

    assert atualizado.email == "nova@exemplo.com"
    assert atualizado.nome == "Maria Silva"
    assert atualizado.telefone == "73999998888"
    assert servico.buscar(criado.id) == atualizado


def test_atualizar_com_dado_invalido_nao_altera_o_cliente(servico):
    criado = servico.cadastrar("Maria Silva", CPF_A, "maria@exemplo.com")

    with pytest.raises(ValidacaoError, match="e-mail"):
        servico.atualizar(criado.id, email="invalido")

    assert servico.buscar(criado.id) == criado


def test_atualizar_com_telefone_vazio_remove_o_telefone(servico):
    criado = servico.cadastrar("Maria Silva", CPF_A, "maria@exemplo.com", "73999998888")

    assert servico.atualizar(criado.id, telefone="").telefone is None


def test_atualizar_cliente_inexistente_levanta_erro(servico):
    with pytest.raises(ClienteNaoEncontradoError):
        servico.atualizar(42, nome="Fulano de Tal")


def test_atualizar_para_cpf_de_outro_cliente_levanta_erro_sem_tentar_gravar():
    repositorio = Mock(wraps=RepositorioMemoria())
    servico = ClienteService(repositorio)
    servico.cadastrar("Maria Silva", CPF_A, "maria@exemplo.com")
    segundo = servico.cadastrar("João Souza", CPF_B, "joao@exemplo.com")
    repositorio.atualizar.reset_mock()

    with pytest.raises(ClienteDuplicadoError):
        servico.atualizar(segundo.id, cpf=CPF_A)

    repositorio.atualizar.assert_not_called()


def test_atualizar_mantendo_o_proprio_cpf_e_permitido(servico):
    criado = servico.cadastrar("Maria Silva", CPF_A, "maria@exemplo.com")

    assert servico.atualizar(criado.id, cpf=CPF_A, nome="Maria Souza").nome == "Maria Souza"


def test_remover_apaga_o_cliente(servico):
    criado = servico.cadastrar("Maria Silva", CPF_A, "maria@exemplo.com")

    servico.remover(criado.id)

    with pytest.raises(ClienteNaoEncontradoError):
        servico.buscar(criado.id)


def test_remover_cliente_inexistente_levanta_erro(servico):
    with pytest.raises(ClienteNaoEncontradoError):
        servico.remover(42)
