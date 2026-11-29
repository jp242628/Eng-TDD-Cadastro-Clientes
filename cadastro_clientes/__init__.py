"""Cadastro de clientes (CRUD) desenvolvido com TDD.

O pacote está organizado em camadas, da mais interna para a mais externa:

* :mod:`cadastro_clientes.excecoes` – exceções de negócio;
* :mod:`cadastro_clientes.validadores` – regras de validação e normalização;
* :mod:`cadastro_clientes.modelos` – a entidade :class:`~cadastro_clientes.modelos.Cliente`;
* :mod:`cadastro_clientes.repositorio` – persistência (memória e SQLite);
* :mod:`cadastro_clientes.servico` – regras de negócio do CRUD;
* :mod:`cadastro_clientes.cli` – interface de linha de comando.
"""
