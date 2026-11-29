Cadastro de Clientes
====================

CRUD de clientes em Python desenvolvido com **TDD** (*Test-Driven Development*)
para a atividade de Engenharia de Software (UESC).

O sistema cadastra, consulta, atualiza e remove clientes (nome, CPF, e-mail e
telefone), valida os dados e guarda tudo em um banco SQLite. Pode ser usado como
biblioteca (``ClienteService``) ou pela linha de comando.

Início rápido
-------------

.. code-block:: console

   python -m cadastro_clientes adicionar --nome "Maria Silva" --cpf 529.982.247-25 --email maria@exemplo.com
   python -m cadastro_clientes listar

Para rodar os testes: ``python -m pytest``. Mais detalhes no ``README.md`` do projeto.

Como usar como biblioteca
-------------------------

.. code-block:: python

   from cadastro_clientes.repositorio import RepositorioSQLite
   from cadastro_clientes.servico import ClienteService

   servico = ClienteService(RepositorioSQLite("clientes.db"))
   cliente = servico.cadastrar("Maria Silva", "529.982.247-25", "maria@exemplo.com")
   print(servico.listar())

Conteúdo
--------

.. toctree::
   :maxdepth: 2

   api
