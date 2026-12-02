# Situação final do plano ClimateWatch

Este registro atualiza para leitores do repositório o plano e backlog locais, que permanecem em caminhos ignorados pelo Git. O escopo continua sendo um laboratório de estudo em Docker, não um serviço de produção.

## Resultado por fase

| Fase | Estado | Evidência rastreável |
|---|---|---|
| F0 — Planejamento | Concluída localmente | Este resumo e os documentos de arquitetura/plano; sem execução de produto nesta fase. |
| F1 — Fonte e protótipo | Validada localmente | CLI, contrato, fixtures e smoke online curto; ver [F5-05](evidence-f5-05.md) e [fontes](sources-and-licenses.md). |
| F2 — Resiliência batch | Validada localmente | Backfill inclusivo de 30 dias em três localidades, 2.160/2.160 horários; resumo em [F5-05](evidence-f5-05.md). |
| F3 — Spark Declarative Pipelines | Validada localmente | `dry-run`, `run`, oito visões, proveniência, qualidade, Gold e replay; arquitetura em [architecture.md](architecture.md). |
| F4 — Produto e demonstração | Validada localmente com limites | Dashboard, E2E Docker com fixture sintética, seleção local/período e notas em [demo.md](demo.md) e [learning-notes-f4.md](learning-notes-f4.md). |
| F5 — Consolidação | F5-01 a F5-07 concluídas localmente; artefatos integrados por PR | [Evidência F5-01](evidence-f5-01.md), [F5-02](evidence-f5-02.md), [F5-03](evidence-f5-03.md), [F5-04](evidence-f5-04.md), [F5-05](evidence-f5-05.md), [F5-06](evidence-f5-06.md) e [F5-07](evidence-f5-07.md). |

## Estado após a consolidação

- F5-07: concluída. As duas preferências explícitas de `lab_clima` foram relidas no Jota; nenhuma preferência nova exigiu gravação e nenhuma sincronização ampla foi solicitada.
- O workflow GitHub usa disparo manual. Veja os resultados mais recentes na [evidência de manutenção](evidence-ati-042.md).
- Os testes opt-in continuam disponíveis para repetição; cinco skips aparecem na suíte final padrão. Testes Spark e online passaram em suas validações específicas anteriores, mas não fazem parte de cada execução de rotina.
- Os rascunhos sociais não foram publicados. A condição de uso da API gratuita em atividade promocional precisa ser esclarecida; ver [gaps](https://github.com/faelk8/lab_clima/blob/082eb157bce9488583ce28c032e71402d88abaf1/gap.md).
- O [ensaio de manutenção](evidence-ati-042.md) mediu tempo, CPU, memória e disco para a fixture. Custo financeiro e capacidade para outros volumes seguem sem medição.

## Extensões fora do MVP

INMET, forecast, Kafka, ML preditivo, armazenamento em nuvem e escala distribuída ficam como propostas para trabalhos separados. Nenhuma foi implementada ou validada por este fechamento.
