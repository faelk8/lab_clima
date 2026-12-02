# Evidência F5-05 — revisão editorial

## Rascunhos revisados

| Entrega | Arquivo rastreável | Evidência usada |
|---|---|---|
| Post 1/5 — origem e proveniência | `docs/linkedin/01.md` | Registro local F1-08: consulta de um dia para São Paulo, HTTP 200, 1.026 bytes; fontes e atribuição em `docs/sources-and-licenses.md`. |
| Post 2/5 — backfill e qualidade | `docs/linkedin/02.md` | Relatório local F2-06: 30 dias, três localidades, 2.160/2.160 horários, zero lacunas, 84.926 bytes e 15 requests; repetição sem chamadas adicionais. F2-02/F2-05 cobrem os cenários de retry e quarentena. |
| Post 3/5 — Spark Declarative Pipelines | `docs/linkedin-03.md` | Relatório local F3-08: `dry-run` e `run` concluíram as oito visões; DAG e camadas em `docs/architecture.md`. |
| Post 4/5 — demonstração e limites | `docs/linkedin-04.md` | A fixture de F4-06 produziu Bronze 1, Silver 24, Gold diária 1 e indicadores 24; valores sintéticos de 24,0 mm e 20,0 °C, com cobertura 24/24. Detalhes rastreáveis em `docs/learning-notes-f4.md`. |
| Post 5/5 — portal documental | `docs/linkedin-05.md` | F5-04: build Sphinx estrito sem avisos, 27 links/fragmentos, 13 símbolos autodoc e dependências totalmente fixadas em 28 distribuições. |

## Carrossel e roteiro

- Carrossel com cinco slides em `docs/linkedin-carrossel.md`, cada slide associado a uma etapa e evidência do projeto.
- Roteiro de vídeo com cinco quadros que somam 45 segundos em `docs/demo.md`. Usa somente a fixture sintética e quadros indicados para gravação futura; não declara haver capturas ou vídeo existente.

## Termos e publicação

Os [termos atuais da Open-Meteo](https://open-meteo.com/en/terms), verificados em 02/12/2026, limitam a API gratuita ao uso não comercial e citam atividades promocionais entre os exemplos de uso comercial. Por isso, os cinco posts e o carrossel estão marcados como rascunhos locais e não devem ser publicados até confirmar a elegibilidade do uso ou adotar um plano apropriado. Nenhum material foi publicado.

Os relatórios brutos F1-08, F2-02, F2-05, F2-06 e F3-08 estão no diretório local `docs/evidence/`, ignorado pelo `.gitignore`; payloads e dados baixados também não são versionados. Os resultados acima reproduzem somente os dados e as ressalvas daqueles relatórios, sem publicar os arquivos de dados.

## Validação

Resultados em 02/12/2026:

- `python docs/check_social_drafts.py`: PASSOU; os cinco posts têm 980, 966, 1.004, 1.063 e 951 caracteres; carrossel com 5 slides; roteiro com 45 segundos.
- `python docs/check_portal.py`: PASSOU; 38 links/fragmentos locais e 13 símbolos autodoc documentados.
- `PATH=/tmp/climatewatch-docs-venv-final/bin:$PATH make docs`: PASSOU, incluindo build Sphinx com `-W --keep-going` sem avisos.
- `poetry run ruff check docs/check_portal.py docs/check_social_drafts.py`: PASSOU.
- `git diff --check`: PASSOU. Nenhum teste de aplicação foi executado por esta tarefa editorial.
