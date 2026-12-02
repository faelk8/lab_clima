# ClimateWatch — laboratório local de dados climáticos

Projeto didático para praticar coleta batch, proveniência, transformação com Apache Spark Declarative Pipelines (SDP) e exploração local de dados climáticos históricos. A aplicação não é previsão, serviço de produção, risco ou alerta oficial.

O fluxo usual roda o SDP no Docker Compose e grava dados em `data/`. As fixtures do repositório são sintéticas. Consulte [arquitetura](docs/architecture.md), [contratos](docs/data-contracts.md), [runbook](docs/runbook.md), [demo offline](docs/demo.md), [fontes/licenças](docs/sources-and-licenses.md) e [lacunas conhecidas](gap.md).

## Requisitos

- Docker Engine ou Docker Desktop com Docker Compose v2.
- Python 3.12 e Poetry 2.3.4 para lint, testes e para iniciar o dashboard pelo host.
- Java 17 ou 21 no host somente se executar o dashboard localmente. A imagem Docker já instala Java 17 para Spark.

## Preparar e conferir o Docker

Na raiz do repositório:

```bash
poetry sync
docker compose config --quiet
docker compose up --build
```

O serviço Compose é um comando de curta duração que mostra a ajuda da CLI e sai com código zero; ele não fica em segundo plano nem publica portas. Esse `up` constrói e inicia a imagem para validar o ambiente. O pipeline é executado explicitamente pelos comandos `make sdp-dry-run` e `make sdp-run` abaixo.

Por padrão, o contêiner usa UID/GID `1000:1000`. Em Linux, se os IDs locais forem diferentes, copie `.env.example` para `.env`, ajuste `CLIMATEWATCH_UID` e `CLIMATEWATCH_GID` para `id -u` e `id -g` e reconstrua com `docker compose build`. O exemplo não contém credenciais. Configuração e especificação SDP são montadas somente leitura; `data/` é persistente e gravável. Consulte as orientações de permissões e migração de dados no [runbook](docs/runbook.md) antes de mudar proprietário de dados existentes.

## Qualidade e testes

```bash
make setup
make lint
make type
make test-unit
make test-contracts
make test-integration
make test-e2e
make coverage
```

`make test` executa unitários, contratos e integração padrão. `make test-all` também inclui lint, tipos e o E2E offline Docker. Os testes de runtime SDP/Bronze, Silver e replay, além da consulta real à API, são opt-in; confira os skips do relatório. Para repetir a demo sintética sem rede externa, use `make test-e2e` ou siga o [roteiro da demo](docs/demo.md).

O [portal de documentação](docs/index.rst) organiza guias, contratos, ADRs e referência da API. Para gerar HTML localmente, instale o grupo documental isolado com `python -m pip install -r docs/requirements-documentation.txt` e execute `make docs`; o alvo confere links, docstrings e os rascunhos sociais antes do build estrito. O resultado fica em `/tmp/climatewatch-sphinx`. Os diagramas são SVGs locais e abrem sem conexão com a internet.

O [registro de mudanças](CHANGELOG-lab-clima.md) e o [resumo final do plano](docs/plan-f5.md) distinguem o que foi validado localmente dos gates ainda pendentes.

## Pipeline SDP

```bash
make sdp-dry-run
make sdp-run
```

Os alvos inicializam o catálogo Hive na primeira execução. O `dry-run` valida o grafo; `run` lê os objetos raw existentes e materializa as tabelas persistidas. Nenhum desses comandos baixa dados por conta própria. O catálogo e os warehouses ficam em `data/warehouse/`; preserve-os durante recuperação. Consulte [camadas, schemas e DAG](docs/architecture.md#dag-bronze-silver-e-gold) e os [passos de recuperação](docs/runbook.md#reprocessar-bronze-silver-e-gold).

### Coletar dados históricos reais

A coleta é uma ação explícita, separada do pipeline. Requer acesso de rede e grava em `data/`:

```bash
poetry run climatewatch-download \
  --location-id br-sp-sao-paulo \
  --start 2024-01-01 --end 2024-01-01 \
  --variables temperature_2m,precipitation
```

Após coletar, execute `make sdp-dry-run` e `make sdp-run` para preencher o warehouse antes de abrir o dashboard. Para simular múltiplas janelas, consulte o [runbook](docs/runbook.md). O uso gratuito da Open-Meteo é não comercial e os dados exigem atribuição; confira os [termos atuais](https://open-meteo.com/en/terms) antes de usar ou redistribuir. Dados baixados não são versionados por padrão. Sem coleta real, `make test-e2e` continua sendo a demonstração offline; sua fixture e warehouse são descartáveis.

## Dashboard local

Depois de materializar Gold com o SDP, inicie o painel em Docker e publique a porta somente no loopback do host:

```bash
docker compose run --rm --publish 127.0.0.1:8765:8765 climatewatch \
  python -m climatewatch.interfaces.dashboard --host 0.0.0.0 --port 8765
```

Abra <http://127.0.0.1:8765>. O painel consulta somente as tabelas Gold locais; não inicia coleta nem acessa a API. `Ctrl+C` encerra e remove esse contêiner. O Compose padrão não publica portas. Como alternativa de desenvolvimento, `make dashboard` inicia o painel pelo Poetry do host, que precisa de Java 17 ou 21. A demo E2E também confere o HTML pelo loopback do contêiner, usando volume temporário que é removido ao final.

## Encerrar e preservar os dados

`docker compose run --rm` remove o contêiner ao concluir. Se o comando `up` anterior deixou o serviço encerrado, limpe somente os recursos Compose com:

```bash
docker compose down
```

Os dados são bind mounts no host e permanecem em `data/`. Não use `docker compose down --volumes` para tentar limpar dados: o laboratório não precisa remover o warehouse durante a rotina normal. Consulte [runbook](docs/runbook.md#encerramento-e-persistência).
