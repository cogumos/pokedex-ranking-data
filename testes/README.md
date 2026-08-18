# Testes — Pokedex Ranking Data

Suíte em **pytest** dividida em três frentes, todas independentes do navegador.
Nenhum teste altera o comportamento da aplicação: os módulos são importados como
biblioteca e as rotas são exercitadas pelo cliente de teste do próprio Flask.

## Instalação

```bash
pip install -r requirements.txt -r requisitos-testes.txt
```

## Execução

```bash
pytest                    # tudo
pytest -m unitario        # regras puras, sem rede
pytest -m api             # rotas Flask, sem servidor e sem navegador
pytest -m contrato        # contrato da PokéAPI real (exige internet)
```

## O que cada frente cobre

### `test_contrato_pokeapi.py` — contrato e schema

A aplicação depende de uma API pública que pode mudar sem aviso. Cada schema
descreve **apenas os campos que o código realmente lê** — campos extras da
PokéAPI são permitidos de propósito, porque contrato é sobre o que quebraria
esta aplicação, não sobre tudo que a API oferece.

| Endpoint | O que garante |
|---|---|
| `/pokemon?limit=1` | `count` existe e é maior que zero — `obter_total_pokemon` depende disso |
| `/pokemon/{id}` | `id`, `name`, `types[].type.name`, `stats[].stat.name`, `sprites`, `species.url` |
| `/type/{tipo}` | as seis listas de `damage_relations` que sustentam a vantagem de tipo |
| `/move/{golpe}` | `type.name`, `damage_class.name` e o nome em inglês |
| `/evolution-chain/{id}` | estrutura recursiva `chain → evolves_to` |

Se a PokéAPI renomear um campo, o teste falha **antes** de o usuário ver dado
errado na tela.

### `test_parser_json.py` — o ponto mais frágil da coleta

`converter_texto_em_json` recebe texto do Selenium, não objeto. Se o navegador
embrulhar a resposta em HTML, acrescentar ruído ou truncar o conteúdo, é aqui
que a aplicação quebra. Os testes cobrem JSON limpo, JSON dentro de HTML, ruído
antes e depois, texto vazio e JSON truncado — este último precisa **falhar**,
nunca devolver objeto parcial.

### `test_api_flask.py` — contrato das rotas

O painel faz *polling* em `/estado`. Os testes fixam as doze chaves que a
interface consome e os tipos de cada uma. As rotas que disparam Selenium
(`/iniciar`, `/continuar`, `/estrategia`) ficam de fora de propósito: exigem
navegador real e pertencem a uma suíte E2E separada.

## Estado atual

```
57 testes — 57 passando
├── 26 de API
├── 17 unitários
└── 14 de contrato
```
