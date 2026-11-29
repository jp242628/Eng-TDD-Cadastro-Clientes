import subprocess
import sys
from pathlib import Path

import pytest

from cadastro_clientes.cli import main

RAIZ = Path(__file__).resolve().parents[1]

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


def test_listar_sem_clientes_avisa_que_nao_ha_resultados(db, capsys):
    assert executar(db, "listar") == 0
    assert capsys.readouterr().out.strip() == "Nenhum cliente encontrado."


def test_listar_ordena_por_nome_formata_telefone_fixo_e_aceita_filtro(db, capsys):
    adicionar(db, "Zeca Lima", CPF_B, "zeca@exemplo.com", "7332310000")
    adicionar(db, "Ana Costa", CPF_A, "ana@exemplo.com")
    capsys.readouterr()  # descarta a saída dos cadastros

    executar(db, "listar")
    linhas = capsys.readouterr().out.strip().splitlines()

    assert linhas == [
        "[2] Ana Costa | 529.982.247-25 | ana@exemplo.com | -",
        "[1] Zeca Lima | 111.444.777-35 | zeca@exemplo.com | (73) 3231-0000",
    ]

    executar(db, "listar", "--nome", "zeca")
    assert capsys.readouterr().out.strip().splitlines() == [linhas[1]]


def test_buscar_mostra_o_cliente(db, capsys):
    adicionar(db, "Maria Silva", CPF_A, "maria@exemplo.com")
    capsys.readouterr()

    assert executar(db, "buscar", "1") == 0
    assert capsys.readouterr().out.strip() == "[1] Maria Silva | 529.982.247-25 | maria@exemplo.com | -"


def test_buscar_inexistente_mostra_erro_e_devolve_codigo_1(db, capsys):
    assert executar(db, "buscar", "99") == 1

    saida = capsys.readouterr()
    assert saida.out == ""
    assert saida.err.strip() == "Erro: Cliente 99 não encontrado."


def test_atualizar_altera_os_campos_informados_e_limpa_o_telefone(db, capsys):
    adicionar(db, "Maria Silva", CPF_A, "maria@exemplo.com", "73999998888")
    capsys.readouterr()

    codigo = executar(db, "atualizar", "1", "--email", "nova@exemplo.com", "--telefone", "")

    assert codigo == 0
    assert capsys.readouterr().out.strip() == (
        "Cliente atualizado: [1] Maria Silva | 529.982.247-25 | nova@exemplo.com | -"
    )


def test_remover_apaga_o_cliente(db, capsys):
    adicionar(db, "Maria Silva", CPF_A, "maria@exemplo.com")
    capsys.readouterr()

    assert executar(db, "remover", "1") == 0
    assert capsys.readouterr().out.strip() == "Cliente 1 removido."
    assert executar(db, "buscar", "1") == 1


def test_dados_invalidos_mostram_erro_e_nao_cadastram(db, capsys):
    assert adicionar(db, "Maria Silva", "111.111.111-11", "maria@exemplo.com") == 1
    assert capsys.readouterr().err.strip() == "Erro: O CPF é inválido."

    executar(db, "listar")
    assert capsys.readouterr().out.strip() == "Nenhum cliente encontrado."


def test_cpf_repetido_mostra_erro(db, capsys):
    adicionar(db, "Maria Silva", CPF_A, "maria@exemplo.com")
    capsys.readouterr()

    assert adicionar(db, "Outra Maria", CPF_A, "outra@exemplo.com") == 1
    assert "Já existe cliente com o CPF 52998224725" in capsys.readouterr().err


def test_comando_ausente_sai_com_codigo_2(db):
    with pytest.raises(SystemExit) as erro:
        main(["--db", db])

    assert erro.value.code == 2


def test_executa_como_modulo_python(tmp_path):
    resultado = subprocess.run(
        [sys.executable, "-m", "cadastro_clientes", "--db", str(tmp_path / "clientes.db"), "listar"],
        cwd=RAIZ,
        capture_output=True,
        text=True,
    )

    assert resultado.returncode == 0
    assert resultado.stdout.strip() == "Nenhum cliente encontrado."
