# F5-03 — README, arquitetura e runbook

Execução em 2 de dezembro de 2026 para a Issue #50. O relatório usa caminho rastreável fora de `docs/evidence/`, ignorado pelo `.gitignore` preservado.

## Comandos observados

- `POETRY_VIRTUALENVS_IN_PROJECT=false POETRY_VIRTUALENVS_PATH=/tmp/climatewatch-f5-02-clean-venvs POETRY_CACHE_DIR=/tmp/climatewatch-f5-02-clean-cache make setup`: passou; Poetry não precisou instalar ou atualizar dependências.
- `docker compose config --quiet`: passou.
- `docker compose up --build`: construiu a imagem, iniciou o serviço one-shot, exibiu a ajuda da CLI e saiu com código 0. Confirmou que Compose não é servidor persistente.
- `docker compose down`: removeu o contêiner encerrado e a rede do projeto; não removeu os bind mounts de `data/`. `docker compose ps --all` ficou sem contêineres.
- `docker compose run --rm --publish 127.0.0.1:18765:8765 climatewatch python -m climatewatch.interfaces.dashboard --help`: passou e confirmou os parâmetros `--host`/`--port` no contêiner. A checagem de ajuda não iniciou Spark nem tocou no warehouse existente.
- O fluxo SDP `dry-run`/`run` foi validado anteriormente em snapshot descartável pela F5-01, Issue #46, PR #47; não foi repetido no warehouse local existente.
- Os alvos de lint, tipos, testes e E2E permanecem cobertos pela execução F5-02, Issue #48, PR #49. Esta entrega alterou somente documentação.

## Documentação

- README atualizado com requisitos, preparação, testes, execução explícita do SDP, coleta opt-in, dashboard e encerramento preservando dados.
- `docs/architecture.md` agora apresenta diagramas Mermaid de contexto, componentes, caminho de dados e o DAG SDP; os schemas e contratos já existentes foram preservados.
- `docs/runbook.md` recebeu instruções de setup, verificações, dashboard em Docker, down seguro, persistência e limites do serviço one-shot.
- 14 links locais/fragmentos em README, arquitetura e runbook foram verificados. `bash -n` aprovou 17 blocos de shell; `git diff --check` passou.
- A publicação de porta foi conferida até `--help`; o dashboard com dados é exercitado pelo E2E no loopback do contêiner. A sessão manual de navegador através de porta publicada não foi repetida, e está em `gap.md`.
- O portal Sphinx não foi criado nesta etapa: F5-04 é dependente e aguarda integração da F5-03.

## Estado dos dados

O repositório já contém um warehouse local. Nenhum `spark-pipelines run`, comando de limpeza de `data/` ou remoção de volume de dados foi executado sobre ele nesta tarefa. O Compose one-shot apenas mostrou a ajuda; `down` removeu o contêiner/rede, enquanto `data/` permaneceu no host.
