"""Testes do parser que extrai JSON da pagina renderizada pelo navegador.

converter_texto_em_json e o ponto mais fragil da coleta: o Selenium devolve
texto, nao objeto. Se o navegador embrulhar a resposta em HTML, adicionar
espaco ou cortar o conteudo, e aqui que a aplicacao quebra.

Rodar apenas estes testes:
    pytest -m unitario
"""

import json

import pytest

pytestmark = [pytest.mark.unitario]


@pytest.fixture()
def converter(modulo_aplicacao):
    return modulo_aplicacao.converter_texto_em_json


class TesteEntradasValidas:
    def test_converte_objeto_json_puro(self, converter):
        assert converter('{"count": 1302}') == {"count": 1302}

    def test_converte_lista_json_pura(self, converter):
        assert converter("[1, 2, 3]") == [1, 2, 3]

    def test_ignora_espacos_em_volta(self, converter):
        assert converter('   \n  {"ok": true}  \n ') == {"ok": True}

    def test_preserva_acentuacao(self, converter):
        resultado = converter('{"nome": "Pokemon Elétrico"}')
        assert resultado["nome"] == "Pokemon Elétrico"

    def test_preserva_tipos_aninhados(self, converter):
        bruto = '{"stats": [{"base_stat": 45, "stat": {"name": "hp"}}]}'
        resultado = converter(bruto)
        assert resultado["stats"][0]["base_stat"] == 45
        assert isinstance(resultado["stats"][0]["base_stat"], int)


class TesteExtracaoDeTextoSujo:
    """O navegador nem sempre entrega JSON limpo."""

    def test_extrai_objeto_cercado_por_html(self, converter):
        bruto = '<html><body><pre>{"count": 7}</pre></body></html>'
        assert converter(bruto) == {"count": 7}

    def test_extrai_objeto_com_ruido_antes_e_depois(self, converter):
        bruto = 'Carregando...\n{"id": 25, "name": "pikachu"}\nfim da resposta'
        assert converter(bruto) == {"id": 25, "name": "pikachu"}

    def test_extrai_lista_quando_vem_antes_do_objeto(self, converter):
        bruto = 'lixo [1, 2] mais lixo'
        assert converter(bruto) == [1, 2]

    def test_escolhe_o_primeiro_delimitador_que_aparece(self, converter):
        """Ha { e [ no texto: o parser deve comecar pelo que vier primeiro."""
        bruto = 'ruido {"a": [1, 2]} ruido'
        assert converter(bruto) == {"a": [1, 2]}


class TesteEntradasInvalidas:
    def test_texto_vazio_gera_erro_explicito(self, converter):
        with pytest.raises(ValueError, match="resposta vazia"):
            converter("")

    def test_none_gera_erro_explicito(self, converter):
        with pytest.raises(ValueError, match="resposta vazia"):
            converter(None)

    def test_apenas_espacos_gera_erro_explicito(self, converter):
        with pytest.raises(ValueError, match="resposta vazia"):
            converter("   \n\t  ")

    def test_texto_sem_json_propaga_erro_de_decodificacao(self, converter):
        with pytest.raises(json.JSONDecodeError):
            converter("pagina de erro 500 do servidor")

    def test_json_truncado_nao_retorna_dado_parcial(self, converter):
        """Preferimos falhar a devolver um objeto incompleto."""
        with pytest.raises(json.JSONDecodeError):
            converter('{"count": 130')


class TesteFormatacaoDeErro:
    def test_remove_stacktrace_do_selenium(self, modulo_aplicacao):
        bruto = "no such element: Unable to locate\nStacktrace:\n#0 0x55 <unknown>"
        resultado = modulo_aplicacao.formatar_erro_curto(bruto)
        assert "Stacktrace" not in resultado
        assert resultado.startswith("no such element")

    def test_trunca_mensagem_muito_longa(self, modulo_aplicacao):
        resultado = modulo_aplicacao.formatar_erro_curto("x" * 400)
        assert len(resultado) == 260
        assert resultado.endswith("...")

    def test_mensagem_vazia_tem_texto_padrao(self, modulo_aplicacao):
        assert modulo_aplicacao.formatar_erro_curto("") == "erro desconhecido"
        assert modulo_aplicacao.formatar_erro_curto("   \n  ") == "erro desconhecido"
