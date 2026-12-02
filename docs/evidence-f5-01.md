# F5-01 — Auditoria local de configuração e Docker

Executada em 2 de dezembro de 2026 para a Issue #46. O diretório de evidências previsto pelo backlog é ignorado pelo `.gitignore`; esta cópia rastreável preserva a regra existente.

- Arquivos de ambiente rastreados: nenhum. Arquivo local `.env`: ausente; `.env.example` contém somente UID/GID, sem credenciais.
- `.gitignore` ignora `.env`, raw, warehouse e estado. Variantes como `.env.local` não são ignoradas por Git; a regra foi preservada. `.dockerignore` usa allowlist de build/runtime, exclui arquivos de ambiente e dados locais e inclui somente o YAML requerido pelo opt-in Silver entre os testes.
- `docker compose config --quiet` passou. Configuração efetiva usa `user: 1000:1000`, publica zero portas, monta `config/` e `spark-pipeline.yml` somente leitura e monta `data/` gravável.
- `docker compose build --progress plain` passou com contexto allowlist de 386,95 kB. O Dockerfile instalou o usuário/grupo não-root UID/GID 1000 e concluiu o build.
- `docker build --build-arg APP_UID=1000 --build-arg APP_GID=100 --tag climatewatch-f5-01-gid100 .` passou; runtime mostrou UID 1000 e grupo existente `100(users)`, com escrita em `/tmp`.
- `docker compose run --rm climatewatch sh -c 'id; ...'` confirmou `uid=1000(climatewatch) gid=1000(climatewatch)`, escrita e remoção de arquivo temporário em `/app/data`, leitura de configuração e ausência de permissão de escrita em `/app/config/locations.json`.
- `CLIMATEWATCH_F4_E2E=1 poetry run pytest -q tests/e2e/test_offline_demo.py` passou com 1 teste em 66,72 s após adaptar o volume descartável ao usuário não-root; o teste também verifica que a imagem não executa como UID/GID 0. Toda preparação do volume ficou protegida por `try/finally`.
- A especificação `tests/integration/silver-fixture-pipeline.yml` foi incluída explicitamente na allowlist e está presente na imagem Compose; `/app/.aws` e `/app/.netrc` não estão na imagem. `CLIMATEWATCH_SILVER_FIXTURES=1 COMPOSE_PROJECT_NAME=lab_clima /home/rafael/Documentos/github/lab_clima/.venv/bin/pytest -q tests/integration/test_silver_sql_fixtures.py` passou com 1 teste em 28,33 s no snapshot descartável.
- Para a migração, preparei `data/warehouse/f3` root-owned em snapshot descartável, confirmei que UID 1000 não escrevia e apliquei `chown` explícito para 1000:1000. Depois, `offline_demo.py prepare`, `spark-pipelines dry-run` e `spark-pipelines run` passaram; o run concluiu. Nenhum dado do checkout real foi alterado.
- Build com `APP_GID=100` passou e executou como `100(users)`; build com `APP_UID=0` falhou com a mensagem explícita de IDs positivos.
- Verificação dos caminhos rastreados não encontrou `.env`, chaves, certificados ou arquivos nomeados credentials/secrets. Busca textual encontrou apenas nomes usados pela filtragem de campos e pelo teste de descarte de segredo.
- Termos Open-Meteo revistos em 02/12/2026 na [página oficial](https://open-meteo.com/en/terms): serviço gratuito de uso não comercial e dados sob CC BY 4.0; termos podem mudar. O repositório não declara licença própria de código.
- `git diff --check` passou. A checagem de links encontrou zero links internos nos dois documentos alterados.
- A suíte completa da aplicação não foi executada; a validação desta tarefa foi build e execução focada do container, E2E offline, configuração Compose e revisão documental.
