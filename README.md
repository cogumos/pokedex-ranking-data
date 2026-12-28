# pokedex-ranking-data

> Aplicação em Python com Flask e Selenium que coleta dados da PokéAPI, gera rankings e permite explorar estratégias Pokémon em uma interface web temática.

Além da aplicação, o projeto funciona como um laboratório de **Quality Engineering**, combinando automação, API Testing, testes unitários e testes de contrato para validar diferentes camadas do sistema.

`// coletar. validar. analisar.`

![Identidade visual do projeto](assets/readme.svg)


## >_ demonstração

https://github.com/user-attachments/assets/169b9531-aa51-450a-b065-cb8eff231c27


## >_ o que ele faz

- coleta dados da **PokéAPI** utilizando Selenium;
- exibe progresso, logs e Pokémon coletados em tempo real;
- gera ranking automático dos **10 Pokémon com maior soma de stats**;
- permite pausar e retomar a coleta;
- persiste os resultados em `dados/pokedex.json`;
- permite configurar Chrome, Edge ou Firefox;
- exibe cartas 3D interativas;
- analisa fraquezas, resistências e papéis táticos;
- monta times e avalia estratégias ofensivas com métricas e recomendações.

```text
PokéAPI → Selenium → Flask → dados → ranking → estratégia
```

![Diagrama do fluxo Selenium](assets/diagrama_selenium.svg)


## >_ qualidade e testes

A suíte utiliza `pytest` e valida o projeto em três frentes:

- **API:** rotas Flask e contratos esperados pela interface.
- **Unitários:** regras e funções isoladas, sem depender de navegador ou rede.
- **Contrato:** campos da PokéAPI dos quais a aplicação depende, ajudando a detectar mudanças externas antes que afetem o sistema.

```text
57 testes passando
├── 26 de API
├── 17 unitários
└── 14 de contrato
```

Instale as dependências:

```bash
pip install -r requirements.txt -r requisitos-testes.txt
```

Execute toda a suíte:

```bash
pytest
```

Ou por camada:

```bash
pytest -m unitario
pytest -m api
pytest -m contrato
```

> Os testes de contrato utilizam a PokéAPI real e precisam de conexão com a internet.

[Ver documentação detalhada da suíte de testes](testes/README.md)


Os testes unitários, de API Flask e de contrato com a PokéAPI rodam no [GitHub Actions](https://github.com/cogumos/pokedex-ranking-data/actions/workflows/testes.yml).


## >_ como executar

Clone o projeto:

```bash
git clone https://github.com/cogumos/pokedex-ranking-data.git
cd pokedex-ranking-data
```

### Windows

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
py pokedex_ranking_data.py
```

### Linux / macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 pokedex_ranking_data.py
```

A aplicação inicia em:

```text
http://127.0.0.1:5000
```

A interface é aberta automaticamente no navegador.


## >_ estratégia tática

A camada tática utiliza os Pokémon coletados para ir além de um ranking simples de stats.

Ela considera **fraquezas, resistências, imunidades, papéis táticos, composição e cobertura do time**, oferecendo estilos `agressiva`, `equilibrada` ou `segura`, pontuação de `0` a `100` e recomendações de ajuste.

```text
coletar → escolher estratégia → montar time → testar → analisar resultado
```


## >_ stack

`Python` `Flask` `Selenium` `Pytest` `PokéAPI` `JavaScript` `HTML` `CSS`

**Foco:** `Quality Engineering` `Test Automation` `API Testing` `Unit Testing` `Contract Testing` `Schema Validation`
