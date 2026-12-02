# Gaps conhecidos do laboratório

Este projeto é destinado a estudo e prática local em Docker; os itens abaixo não bloqueiam o próximo incremento.

- **Próxima fase F4-06:** aguarda a integração da F4-05 (Issue #40), conforme a dependência registrada na Issue. Não iniciar código ou abrir nova Issue antes do encerramento da entrega atual.
- **Atraso operacional da fonte:** não é calculado porque o manifesto não contém agenda esperada nem horário de publicação da origem. A métrica atual é idade de backfill por dia de calendário, identificada como dado histórico.
- **Manifestos anteriores às métricas HTTP:** tentativas HTTP e retries só são contados nas execuções instrumentadas. O relatório informa quantos lotes têm essas medições e não estima os ausentes.
- **Duração de lotes interrompidos ou legados:** só é resumida quando há `started_at` e `completed_at` válidos. Não se inventa um horário de conclusão para lotes em aberto.
- **Implantação de produção:** autenticação, observabilidade remota, operação distribuída, disponibilidade e publicação de alertas não fazem parte do objetivo deste laboratório.
