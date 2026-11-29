from cadastro_clientes.modelos import Cliente


def test_cria_cliente_valido_com_cpf_e_email_normalizados():
    cliente = Cliente(nome="Maria Silva", cpf="529.982.247-25", email="  Maria@Exemplo.com ")

    assert cliente.nome == "Maria Silva"
    assert cliente.cpf == "52998224725"
    assert cliente.email == "maria@exemplo.com"
    assert cliente.telefone is None
    assert cliente.id is None
