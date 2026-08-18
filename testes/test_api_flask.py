"""Testes das rotas Flask usando o cliente de teste do proprio Flask.

Nenhum servidor sobe e nenhum navegador abre: exercitamos apenas as rotas
de leitura e as validacoes de entrada. As rotas que disparam Selenium
(/iniciar, /continuar, /estrategia) ficam fora de proposito - elas exigem
navegador real e pertencem a uma suite E2E separada.
"""

import pytest

pytestmark = [pytest.mark.api]

CHAVES_OBRIGATORIAS_DO_ESTADO = [
    "em_execucao",
    "pausado",
    "resumivel",
    "parar_solicitado",
    "logs",
    "pokemons",
    "ranking",
    "estrategia",
    "erro",
    "progresso",
    "modo",
    "configuracao",
]


class TestePaginaInicial:
    def test_pagina_inicial_responde_200(self, cliente):
        resposta = cliente.get("/")
        assert resposta.status_code == 200

    def test_pagina_inicial_entrega_html(self, cliente):
        resposta = cliente.get("/")
        assert "text/html" in resposta.headers["Content-Type"]


class TesteRotaEstado:
    """O painel faz polling em /estado. Se o contrato mudar, a tela quebra."""

    def test_estado_responde_200_com_json(self, cliente):
        resposta = cliente.get("/estado")
        assert resposta.status_code == 200
        assert resposta.is_json

    @pytest.mark.parametrize("chave", CHAVES_OBRIGATORIAS_DO_ESTADO)
    def test_estado_expoe_a_chave(self, cliente, chave):
        corpo = cliente.get("/estado").get_json()
        assert chave in corpo, f"o painel espera a chave {chave}"

    def test_flags_de_controle_sao_booleanas(self, cliente):
        corpo = cliente.get("/estado").get_json()
        for chave in ["em_execucao", "pausado", "resumivel", "parar_solicitado"]:
            assert isinstance(corpo[chave], bool), f"{chave} deveria ser booleano"

    def test_colecoes_sao_listas(self, cliente):
        corpo = cliente.get("/estado").get_json()
        for chave in ["logs", "pokemons", "ranking"]:
            assert isinstance(corpo[chave], list), f"{chave} deveria ser lista"

    def test_estado_e_serializavel_sem_perda(self, cliente):
        """obter_estado_publico faz json.loads(json.dumps(...)) internamente."""
        resposta = cliente.get("/estado")
        assert resposta.get_json() is not None

    def test_estado_inicial_nao_reporta_execucao(self, cliente):
        corpo = cliente.get("/estado").get_json()
        assert corpo["em_execucao"] is False


class TesteMetodosNaoPermitidos:
    """Rotas POST nao podem responder a GET, e vice-versa."""

    @pytest.mark.parametrize(
        "rota", ["/iniciar", "/continuar", "/parar", "/configuracao", "/apagar"]
    )
    def test_rota_de_post_recusa_get(self, cliente, rota):
        assert cliente.get(rota).status_code == 405

    def test_rota_de_estado_recusa_post(self, cliente):
        assert cliente.post("/estado").status_code == 405


class TesteRotaInexistente:
    def test_rota_desconhecida_responde_404(self, cliente):
        assert cliente.get("/rota-que-nao-existe").status_code == 404
