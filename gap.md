# Gaps conhecidos do laboratório

Este projeto é destinado a estudo e prática local em Docker; os itens abaixo não bloqueiam o próximo incremento.

- **Atraso operacional da fonte:** não é calculado porque o manifesto não contém agenda esperada nem horário de publicação da origem. A métrica atual é idade de backfill por dia de calendário, identificada como dado histórico.
- **Manifestos anteriores às métricas HTTP:** tentativas HTTP e retries só são contados nas execuções instrumentadas. O relatório informa quantos lotes têm essas medições e não estima os ausentes.
- **Tráfego de rede:** a contagem HTTP mede bytes do corpo fornecidos pelo leitor. Cabeçalhos, enquadramento e bytes retidos abaixo do leitor em falhas não entram nessa medida.
- **Duração de lotes interrompidos ou legados:** só é resumida quando há `started_at` e `completed_at` válidos. Não se inventa um horário de conclusão para lotes em aberto.
- **Implantação de produção:** autenticação, observabilidade remota, operação distribuída, disponibilidade e publicação de alertas não fazem parte do objetivo deste laboratório.
- **Captura visual da demo F4-07:** o E2E valida a resposta HTML do painel dentro do contêiner e remove o volume com a fixture ao final; não há captura de tela nem dados persistidos para uma segunda sessão manual. A demonstração continua reproduzível pelo comando automatizado em `docs/demo.md`, então a captura não bloqueia a Fase 5.
- **Caminhos de rascunho, notas e evidência F4-07:** as regras locais existentes ignoram `docs/linkedin`, `docs/learning-notes.md` e `docs/evidence`. Os documentos rastreáveis usam `docs/linkedin-04.md` e `docs/learning-notes-f4.md`; o relatório `docs/evidence/F4-07.md` permanece local. Nenhuma regra de `.gitignore` foi alterada. A ausência do relatório no Git não bloqueia a entrega, pois os comandos e a checagem documental também ficam no PR.
