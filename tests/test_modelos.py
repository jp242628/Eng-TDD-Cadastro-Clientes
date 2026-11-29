import pytest

from cadastro_clientes.excecoes import ValidacaoError
from cadastro_clientes.modelos import Cliente


def cliente_com(**campos):
    dados = dict(nome="Maria Silva", cpf="529.982.247-25", email="maria@exemplo.com")
    dados.update(campos)
    return Cliente(**dados)


def test_cria_cliente_valido_com_cpf_e_email_normalizados():
    cliente = Cliente(nome="Maria Silva", cpf="529.982.247-25", email="  Maria@Exemplo.com ")

    assert cliente.nome == "Maria Silva"
    assert cliente.cpf == "52998224725"
    assert cliente.email == "maria@exemplo.com"
    assert cliente.telefone is None
    assert cliente.id is None


@pytest.mark.parametrize("nome", ["", "   ", "A"])
def test_nome_vazio_ou_curto_demais_e_rejeitado(nome):
    with pytest.raises(ValidacaoError, match="nome"):
        cliente_com(nome=nome)


def test_nome_tem_espacos_das_pontas_removidos():
    assert cliente_com(nome="  Maria Silva  ").nome == "Maria Silva"


@pytest.mark.parametrize("cpf", ["", "123", "529.982.247-2", "529.982.247-255"])
def test_cpf_com_quantidade_de_digitos_invalida_e_rejeitado(cpf):
    with pytest.raises(ValidacaoError, match="CPF"):
        cliente_com(cpf=cpf)


@pytest.mark.parametrize("cpf", ["529.982.247-26", "123.456.789-00", "111.444.777-36"])
def test_cpf_com_digitos_verificadores_errados_e_rejeitado(cpf):
    with pytest.raises(ValidacaoError, match="CPF"):
        cliente_com(cpf=cpf)


@pytest.mark.parametrize("cpf", ["529.982.247-25", "111.444.777-35", "168.995.350-09", "52998224725"])
def test_cpf_valido_e_aceito_com_ou_sem_mascara(cpf):
    assert cliente_com(cpf=cpf).cpf.isdigit()


@pytest.mark.parametrize("cpf", ["000.000.000-00", "111.111.111-11", "999.999.999-99"])
def test_cpf_com_todos_os_digitos_iguais_e_rejeitado(cpf):
    with pytest.raises(ValidacaoError, match="CPF"):
        cliente_com(cpf=cpf)


@pytest.mark.parametrize(
    "email",
    ["", "maria", "maria@", "@exemplo.com", "maria@exemplo", "maria @exemplo.com", "maria@@exemplo.com"],
)
def test_email_invalido_e_rejeitado(email):
    with pytest.raises(ValidacaoError, match="e-mail"):
        cliente_com(email=email)


def test_telefone_e_opcional():
    assert cliente_com().telefone is None


@pytest.mark.parametrize(
    "entrada, esperado",
    [("(73) 99999-8888", "73999998888"), ("73 3231-0000", "7332310000"), ("", None), ("   ", None)],
)
def test_telefone_e_normalizado_para_somente_digitos(entrada, esperado):
    assert cliente_com(telefone=entrada).telefone == esperado


@pytest.mark.parametrize("telefone", ["123", "(73) 99999-88889", "abc"])
def test_telefone_com_formato_invalido_e_rejeitado(telefone):
    with pytest.raises(ValidacaoError, match="telefone"):
        cliente_com(telefone=telefone)
