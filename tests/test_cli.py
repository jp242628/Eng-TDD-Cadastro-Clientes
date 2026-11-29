import pytest

from cadastro_clientes.cli import main

CPF_A = "529.982.247-25"
CPF_B = "111.444.777-35"


@pytest.fixture
def db(tmp_path):
    return str(tmp_path / "clientes.db")


def executar(db, *argumentos):
    return main(["--db", db, *argumentos])


def adicionar(db, nome, cpf, email, telefone=None):
    argumentos = ["adicionar", "--nome", nome, "--cpf", cpf, "--email", email]
    if telefone:
        argumentos += ["--telefone", telefone]
    return executar(db, *argumentos)


def test_adicionar_cadastra_o_cliente_e_mostra_o_resumo(db, capsys):
    codigo = adicionar(db, "Maria Silva", CPF_A, "maria@exemplo.com", "73999998888")

    assert codigo == 0
    assert capsys.readouterr().out.strip() == (
        "Cliente cadastrado: [1] Maria Silva | 529.982.247-25 | maria@exemplo.com | (73) 99999-8888"
    )
