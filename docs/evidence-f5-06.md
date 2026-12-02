# Evidência F5-06 — fechamento do MVP local

## Estado consolidado

O MVP didático de coleta histórica, transformação Spark e exploração local está implementado e validado em Docker/local. Isso não significa serviço de produção. A conferência final da memória Jota foi concluída na [F5-07](evidence-f5-07.md).

## Matriz de requisitos

| Requisito | Estado | Evidência rastreável |
|---|---|---|
| Três localidades brasileiras e pelo menos 30 dias | **PASSOU localmente** — 2.160 de 2.160 horários, 0 lacunas e 15 janelas no intervalo medido | Resumo e ressalvas em [F5-05](evidence-f5-05.md); localidades e origem em [sources-and-licenses.md](sources-and-licenses.md). |
| Downloader, raw íntegro e proveniência | **PASSOU localmente** — CLI e armazenamento com hash/manifesto; a API foi chamada explicitamente | [F5-05](evidence-f5-05.md), [data-contracts.md](data-contracts.md) e testes `tests/unit/test_download.py`, `tests/unit/test_raw_store.py`. |
| Cache, retries, orçamento, idempotência, retomada e quarentena | **PASSOU localmente** — falhas simuladas, replay e registros preservados | [runbook.md](runbook.md), testes `test_http_policy.py`, `test_batch_manifest.py`, `test_resume.py` e `test_ingestion_failures.py`. |
| UTC, fusos, deduplicação, correções e DST | **PASSOU nas validações específicas** — os testes SDP de tempo/replay foram executados; há cinco skips opt-in na suíte final padrão | [data-contracts.md](data-contracts.md), [architecture.md](architecture.md) e teste `tests/integration/test_pipeline_replay.py`. |
| Cálculos Gold e correções históricas | **PASSOU em fixtures e replay** — agregados comparados com valores esperados, lacunas preservadas e correção recalculada | [architecture.md](architecture.md) e teste `tests/integration/test_pipeline_replay.py`. |
| Bronze, Silver e Gold no runtime SDP | **PASSOU localmente** — dry-run e run materializaram oito visões | [architecture.md](architecture.md), evidência editorial [F5-05](evidence-f5-05.md) e teste `tests/integration/test_bronze.py`. |
| Dashboard, série diária e mapa local | **PASSOU em testes locais**; sessão manual no navegador com warehouse real não repetida | [demo.md](demo.md), `tests/integration/test_dashboard.py` e [gaps](https://github.com/faelk8/lab_clima/blob/082eb157bce9488583ce28c032e71402d88abaf1/gap.md). |
| Limiares demonstrativos e limites científicos | **PASSOU em testes de fronteira**; os valores seguem identificados como experimentais e não são alertas | [data-contracts.md](data-contracts.md), [demo.md](demo.md) e `tests/unit/test_thresholds.py`. |
| Métricas batch e recuperação operacional | **PASSOU em testes locais** — resumos expõem contagens e recuperações exercitam falhas; latência/freshness operacionais não medidas | [runbook.md](runbook.md), `tests/unit/test_batch_metrics.py` e `tests/integration/test_ingestion_failures.py`. |
| Demonstração offline em Docker | **PASSOU** — fixture sintética, replay e resposta HTTP pelo loopback do contêiner | [notas F4](learning-notes-f4.md) e [F5-03](evidence-f5-03.md). Os valores da fixture não são observações meteorológicas. |
| Atribuição, termos e licença do projeto | **PENDENTE em parte** — CC BY 4.0 e limites da API documentados; publicação promocional depende da condição comercial; o repositório não declara licença própria de código | [fontes e licenças](sources-and-licenses.md), [F5-05](evidence-f5-05.md) e [gaps](https://github.com/faelk8/lab_clima/blob/082eb157bce9488583ce28c032e71402d88abaf1/gap.md). |
| Qualidade final e reprodutibilidade | **PASSOU localmente** — 54 unitários, 7 contratos, 14 integrações padrão, 1 E2E, cobertura reportada de 86%; 5 casos opt-in pulados na execução final de integração/cobertura | [F5-02](evidence-f5-02.md). Instalação limpa com Python 3.12 também passou. |
| Sphinx, API e documentação editorial | **PASSOU localmente** — build estrito sem avisos, links/docstrings verificados e cinco posts no intervalo editorial | [F5-04](evidence-f5-04.md), [F5-05](evidence-f5-05.md) e [portal](index.rst). |
| Publicação de posts, vídeo ou carrossel | **PENDENTE por decisão de escopo e termos** — todos são rascunhos não publicados; a API gratuita limita uso a finalidade não comercial e cita promoção como comercial | [F5-05](evidence-f5-05.md) e [gaps](https://github.com/faelk8/lab_clima/blob/082eb157bce9488583ce28c032e71402d88abaf1/gap.md). |
| Workflow GitHub remoto | **NÃO EXECUTADO** — configurado para disparo manual; as validações descritas são locais | [F5-02](evidence-f5-02.md). |

## Execução final

Resultados de F5-02, executados antes deste relatório: Ruff sem achados; mypy em 24 módulos; 54 unitários; 7 contratos; 14 integrações e cinco skips opt-in; 1 E2E Docker; 75 testes da medição de cobertura, cinco skips e cobertura combinada de linhas/branches em 86%. `poetry sync` passou em ambiente limpo. Estes números são resultados locais e não uma execução de CI remota.

F5-06 só consolidou evidências e documentos; não mudou lógica da aplicação nem reexecutou a suíte de código. A correção editorial da frase de fontes sobre o backfill histórico também foi incorporada. Nesta tarefa, a documentação e os links são validados pelo build Sphinx estrito após a atualização.

## Medições e custos

- Backfill F2-06: 30 dias inclusivos, três localidades, 2.160/2.160 horários, 84.926 bytes raw, 15 requests e repetição sem chamadas adicionais. O dado é de produto histórico modelado; raw/manifestos permanecem locais e ignorados pelo Git.
- Demo sintética F4-06: 1 Bronze, 24 observações Silver, 1 Gold diária e 24 indicadores; 24,0 mm, 20,0 °C e cobertura 24/24 são valores da fixture.
- Baseline de cobertura pytest: 86% linhas e branches no processo local, sem meta mínima definida e sem contar subprocessos Spark.
- Custos financeiros, CPU, memória, disco máximo e performance não foram medidos de forma consolidada. O projeto não declara custo zero ou capacidade operacional; veja [gap.md](https://github.com/faelk8/lab_clima/blob/082eb157bce9488583ce28c032e71402d88abaf1/gap.md).

## Limites e extensões

Este laboratório não produz previsão, medição confirmada por estação, avaliação de risco ou alerta oficial. Integração INMET, forecast, Kafka, ML, nuvem e operação distribuída não fazem parte do MVP. A [revisão de manutenção](evidence-ati-042.md) registra os SVGs locais, a sessão do dashboard com warehouse sintético e a decisão de manter o código sem licença por enquanto. As pendências registradas nessa revisão estão no [histórico](https://github.com/faelk8/lab_clima/blob/082eb157bce9488583ce28c032e71402d88abaf1/gap.md).

O resumo de fases e a etapa seguinte estão em [plan-f5.md](plan-f5.md); mudanças agrupadas estão no [registro de mudanças](https://github.com/faelk8/lab_clima/blob/main/CHANGELOG-lab-clima.md).

## Validação desta entrega documental

- `PATH=/tmp/climatewatch-docs-venv-final/bin:$PATH make docs`: PASSOU; checou 78 links/fragmentos, 13 símbolos autodoc, os cinco posts, os cinco slides e 45 segundos; Sphinx terminou com `-W --keep-going` sem avisos.
- `git diff --check`: PASSOU.
- Nenhum teste de aplicação ou custo monetário foi executado/medido nesta etapa.
