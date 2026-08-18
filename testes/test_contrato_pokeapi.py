"""Testes de contrato e schema contra a PokeAPI.

A aplicacao depende de uma API publica que pode mudar sem aviso. Cada teste
aqui descreve um campo que o codigo realmente le - se a PokeAPI alterar a
estrutura, o teste falha antes do usuario ver dado errado na tela.

Rodar apenas estes testes:
    pytest -m contrato
"""

import pytest

# Se jsonschema nao estiver instalado, o modulo inteiro e pulado em vez de
# derrubar a coleta da suite.
jsonschema = pytest.importorskip("jsonschema")
validate = jsonschema.validate

pytestmark = [pytest.mark.contrato]


# --------------------------------------------------------------------------
# Schemas: descrevem apenas o que a aplicacao consome, nao a API inteira.
# Campos extras da PokeAPI sao permitidos de proposito - contrato e sobre
# o que quebraria o nosso codigo, nao sobre o que a API oferece.
# --------------------------------------------------------------------------

SCHEMA_LISTAGEM = {
    "type": "object",
    "required": ["count", "results"],
    "properties": {
        "count": {"type": "integer", "minimum": 1},
        "results": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["name", "url"],
                "properties": {
                    "name": {"type": "string", "minLength": 1},
                    "url": {"type": "string", "pattern": r"^https://pokeapi\.co/api/v2/"},
                },
            },
        },
    },
}

SCHEMA_POKEMON = {
    "type": "object",
    "required": ["id", "name", "types", "stats", "sprites", "species"],
    "properties": {
        "id": {"type": "integer", "minimum": 1},
        "name": {"type": "string", "minLength": 1},
        "types": {
            "type": "array",
            "minItems": 1,
            "items": {
                "type": "object",
                "required": ["type"],
                "properties": {
                    "type": {
                        "type": "object",
                        "required": ["name"],
                        "properties": {"name": {"type": "string", "minLength": 1}},
                    }
                },
            },
        },
        "stats": {
            "type": "array",
            "minItems": 6,
            "items": {
                "type": "object",
                "required": ["base_stat", "stat"],
                "properties": {
                    "base_stat": {"type": "integer", "minimum": 0},
                    "stat": {
                        "type": "object",
                        "required": ["name"],
                        "properties": {"name": {"type": "string", "minLength": 1}},
                    },
                },
            },
        },
        "sprites": {"type": "object"},
        "species": {
            "type": "object",
            "required": ["url"],
            "properties": {"url": {"type": "string", "minLength": 1}},
        },
    },
}

SCHEMA_TIPO = {
    "type": "object",
    "required": ["damage_relations"],
    "properties": {
        "damage_relations": {
            "type": "object",
            "required": [
                "double_damage_to",
                "half_damage_to",
                "no_damage_to",
                "double_damage_from",
                "half_damage_from",
                "no_damage_from",
            ],
            "additionalProperties": {
                "type": "array",
                "items": {
                    "type": "object",
                    "required": ["name"],
                    "properties": {"name": {"type": "string"}},
                },
            },
        }
    },
}

SCHEMA_GOLPE = {
    "type": "object",
    "required": ["name", "type", "damage_class", "names"],
    "properties": {
        "name": {"type": "string", "minLength": 1},
        "type": {
            "type": "object",
            "required": ["name"],
            "properties": {"name": {"type": "string", "minLength": 1}},
        },
        "damage_class": {
            "type": "object",
            "required": ["name"],
            "properties": {"name": {"type": "string", "minLength": 1}},
        },
        "names": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["language"],
                "properties": {
                    "language": {
                        "type": "object",
                        "required": ["name"],
                        "properties": {"name": {"type": "string"}},
                    }
                },
            },
        },
    },
}

SCHEMA_CADEIA_EVOLUCAO = {
    "type": "object",
    "required": ["chain"],
    "properties": {
        "chain": {
            "type": "object",
            "required": ["species", "evolves_to"],
            "properties": {
                "species": {
                    "type": "object",
                    "required": ["name"],
                    "properties": {"name": {"type": "string", "minLength": 1}},
                },
                "evolves_to": {"type": "array"},
            },
        }
    },
}


class TesteContratoListagem:
    def test_listagem_expoe_total_de_pokemon(self, buscar_json):
        """obter_total_pokemon le dados[count] e falha se vier <= 0."""
        dados = buscar_json("/pokemon?limit=1")
        validate(instance=dados, schema=SCHEMA_LISTAGEM)
        assert int(dados["count"]) > 0

    def test_listagem_respeita_o_limite_pedido(self, buscar_json):
        dados = buscar_json("/pokemon?limit=5")
        assert len(dados["results"]) == 5


class TesteContratoPokemon:
    @pytest.mark.parametrize("identificador", [1, 25, 150])
    def test_pokemon_mantem_os_campos_consumidos(self, buscar_json, identificador):
        """id, name, types, stats, sprites e species.url sao lidos direto."""
        dados = buscar_json(f"/pokemon/{identificador}")
        validate(instance=dados, schema=SCHEMA_POKEMON)

    def test_stats_trazem_os_seis_atributos_esperados(self, buscar_json):
        """analise_tatica monta o mapa stat.name -> base_stat e le 'attack'."""
        dados = buscar_json("/pokemon/25")
        nomes = {item["stat"]["name"] for item in dados["stats"]}
        esperados = {
            "hp",
            "attack",
            "defense",
            "special-attack",
            "special-defense",
            "speed",
        }
        assert esperados.issubset(nomes), f"faltando: {esperados - nomes}"

    def test_sprite_de_fallback_continua_disponivel(self, buscar_json):
        """O codigo tenta sprites.other e cai em sprites.front_default."""
        dados = buscar_json("/pokemon/1")
        assert dados["sprites"].get(
            "front_default"
        ), "front_default e o ultimo fallback de imagem"


class TesteContratoTipo:
    @pytest.mark.parametrize("tipo", ["fire", "water", "electric"])
    def test_relacoes_de_dano_mantem_as_seis_chaves(self, buscar_json, tipo):
        """A vantagem de tipo da estrategia depende das seis listas."""
        dados = buscar_json(f"/type/{tipo}")
        validate(instance=dados, schema=SCHEMA_TIPO)

    def test_relacao_conhecida_permanece_verdadeira(self, buscar_json):
        """Regra estavel do jogo: agua causa dano dobrado em fogo."""
        dados = buscar_json("/type/water")
        alvos = [item["name"] for item in dados["damage_relations"]["double_damage_to"]]
        assert "fire" in alvos


class TesteContratoGolpe:
    def test_golpe_traz_tipo_classe_e_nome_em_ingles(self, buscar_json):
        dados = buscar_json("/move/thunderbolt")
        validate(instance=dados, schema=SCHEMA_GOLPE)
        idiomas = {entrada["language"]["name"] for entrada in dados["names"]}
        assert "en" in idiomas, "o codigo procura especificamente o nome em ingles"


class TesteContratoEvolucao:
    def test_cadeia_de_evolucao_e_recursiva(self, buscar_json):
        """coletar_evolucoes percorre chain -> evolves_to recursivamente."""
        dados = buscar_json("/evolution-chain/1")
        validate(instance=dados, schema=SCHEMA_CADEIA_EVOLUCAO)

    def test_cadeia_conhecida_mantem_a_ordem(self, modulo_aplicacao, buscar_json):
        dados = buscar_json("/evolution-chain/1")
        nomes = modulo_aplicacao.coletar_evolucoes(dados["chain"])
        assert nomes[:3] == ["bulbasaur", "ivysaur", "venusaur"]
