"""Configuração do Sphinx para a documentação do código-fonte."""

import os
import sys

# Permite que o autodoc encontre o pacote (a raiz do projeto fica um nível acima)
sys.path.insert(0, os.path.abspath(".."))

project = "Cadastro de Clientes"
author = "João Paulo Santos Luz Pereira"
copyright = "2026, João Paulo Santos Luz Pereira"
release = "0.1.0"
language = "pt_BR"

extensions = [
    "sphinx.ext.autodoc",    # gera a documentação a partir das docstrings
    "sphinx.ext.napoleon",   # entende docstrings no estilo Google (Args, Returns, Raises)
    "sphinx.ext.viewcode",   # adiciona links para o código-fonte
]

napoleon_google_docstring = True
napoleon_numpy_docstring = False
autodoc_member_order = "bysource"

exclude_patterns = ["_build"]
html_theme = "alabaster"
