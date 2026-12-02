# Registro de mudanças — ClimateWatch

Não há release formal: o projeto é um laboratório local de estudo e prática.

## 2026-12-02 — Consolidação F5

- README, arquitetura, runbook e portal Sphinx organizam os comandos locais, contratos, ADRs e referência de API.
- Docker Compose executa o runtime Spark em comandos explícitos; a coleta HTTP e a transformação são ações separadas.
- A suíte foi executada em grupos: lint, mypy, 54 unitários, 7 contratos, 14 integrações, E2E Docker e baseline de cobertura. Detalhes e skips estão em [evidência F5-02](docs/evidence-f5-02.md).
- Cinco posts e o carrossel foram revisados como rascunhos; foi incluído roteiro de 45 segundos. Nenhum conteúdo foi publicado.
- Relatório final, matriz de requisitos e situação do plano foram consolidados em `docs/evidence-f5-06.md` e `docs/plan-f5.md`; F5-07 conferiu no Jota as preferências de escopo Docker e publicação GitHub, sem nova gravação ou sincronização ampla.
- Restrições conhecidas, uso da API, limitações científicas, dashboard, Mermaid/CDN e falta de medições de custo/capacidade estão em [gap.md](gap.md).

## Escopo do produto

O ClimateWatch consulta históricos modelados de clima e demonstra ingestão batch, proveniência, validação, Spark Declarative Pipelines e exploração local. Não é previsão, confirmação por estação, avaliação de risco, alerta oficial nem aplicação de produção.
