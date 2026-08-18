"""Configuração compartilhada da suíte de testes.

A aplicação não é modificada por nenhum teste: os módulos são importados
como bibliotecas e a rota Flask é exercitada pelo cliente de teste do
próprio Flask, sem subir servidor e sem abrir navegador.
"""

import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

BASE_POKEAPI = "https://pokeapi.co/api/v2"


@pytest.fixture(scope="session")
def modulo_aplicacao():
    """Importa o módulo principal uma única vez por sessão."""
    import pokedex_ranking_data

    return pokedex_ranking_data


@pytest.fixture()
def cliente(modulo_aplicacao):
    """Cliente de teste do Flask — não abre porta nem navegador."""
    modulo_aplicacao.aplicacao.config["TESTING"] = True
    with modulo_aplicacao.aplicacao.test_client() as cliente_teste:
        yield cliente_teste


@pytest.fixture(scope="session")
def sessao_http():
    """Sessão HTTP reaproveitada pelos testes de contrato."""
    requests = pytest.importorskip("requests")
    with requests.Session() as sessao:
        sessao.headers.update({"User-Agent": "pokedex-ranking-data-testes"})
        yield sessao


@pytest.fixture(scope="session")
def buscar_json(sessao_http):
    def _buscar(caminho):
        resposta = sessao_http.get(f"{BASE_POKEAPI}{caminho}", timeout=20)
        if resposta.status_code != 200:
            pytest.skip(f"PokéAPI respondeu {resposta.status_code} em {caminho}")
        return resposta.json()

    return _buscar
