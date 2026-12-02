# F5-02 — Suíte final e reprodutibilidade

Execução em 2 de dezembro de 2026 para a Issue #48. A evidência usa este caminho porque `docs/evidence/` está ignorado pelo `.gitignore`, cujas regras foram preservadas.

## Instalação limpa

- `POETRY_VIRTUALENVS_IN_PROJECT=false POETRY_VIRTUALENVS_PATH=/tmp/climatewatch-f5-02-venvs poetry env use "$(command -v python3.12)"`: criou o ambiente descartável fora do checkout.
- `POETRY_CACHE_DIR=/tmp/climatewatch-f5-02-cache POETRY_VIRTUALENVS_IN_PROJECT=false POETRY_VIRTUALENVS_PATH=/tmp/climatewatch-f5-02-venvs poetry sync`: instalou os 24 pacotes travados e o projeto. O primeiro passe sem `POETRY_CACHE_DIR` foi bloqueado porque o sandbox não permite gravar no cache global; a repetição usando `/tmp` passou.
- O grupo de desenvolvimento adiciona `pytest-cov` para que o relatório de cobertura também seja reproduzível pelo lockfile.

## Validação local

| Grupo | Resultado | Evidência |
|---|---|---|
| Ruff | PASSOU | `make lint` — `All checks passed!` |
| Mypy | PASSOU | `make type` — sem erros em 24 arquivos de origem |
| Unitários | PASSOU | `make test-unit` — 54 passaram |
| Contratos | PASSOU | `make test-contracts` — 7 passaram |
| Integração | PASSOU | `make test-integration` — 14 passaram e 5 opt-ins foram pulados |
| E2E Docker offline | PASSOU | `make test-e2e` — 1 passou em 153,66 s; o volume temporário foi removido pelo teste |
| Cobertura local | PASSOU | `make coverage` — 75 passaram, 5 opt-ins pulados, cobertura combinada de linhas e branches reportada em 86% |
| Instalação limpa | PASSOU | `poetry sync` no ambiente novo em `/tmp` usando Python 3.12.12 e `poetry.lock` |
| Workflow GitHub | NÃO EXECUTADO | YAML validado localmente; o workflow só tem `workflow_dispatch`, sem gatilhos automáticos |

A suíte de integração precisou repetir fora do sandbox: `test_dashboard_http_smoke_and_empty_period_message` abre um socket loopback local e o sandbox inicialmente recusou a operação. Na execução autorizada, os 14 testes passaram.

Os cinco skips de integração são verificações opt-in de runtime SDP/Bronze, fixtures Silver, replay e consulta online. A integração HTTP local executou com sucesso. A cobertura não é um gate; não existe meta de cobertura definida no backlog. O relatório conta o processo pytest local, não os processos Spark filhos dos testes Docker.

## Comandos Make

- `make setup`: sincroniza o ambiente com o lockfile.
- `make lint`, `make type`, `make test-unit`, `make test-contracts`, `make test-integration`: executam grupos isolados.
- `make test-e2e`: ativa apenas o E2E offline Docker.
- `make test`: unitários, contratos e integração padrão.
- `make test-all`: lint, tipos, grupos locais e E2E Docker.
- `make coverage`: mede baseline incluindo branches para unitários, contratos e integrações padrão.

O workflow está preparado em `.github/workflows/ci.yml` e não foi disparado no GitHub. As execuções remotas permanecem como trabalho manual futuro.
