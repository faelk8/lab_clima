# Pendências do laboratório ClimateWatch

O [relatório de manutenção](docs/evidence-ati-042.md) registra as correções e medições. O [runbook](docs/runbook.md) descreve os limites de operação.

- **Telemetria incompleta.** Faltam horários de publicação da fonte e uma agenda observável para calcular atraso operacional. Para lotes antigos ou interrompidos abruptamente, o horário final e as métricas HTTP ausentes só podem ser recuperados se houver logs que os comprovem. O relatório contabiliza os bytes lidos no corpo HTTP. Para medir o tráfego total, seria necessário coletar dados no transporte.
- **Variantes de ambiente no Git.** A regra existente cobre `.env`, mas não todas as variantes, como `.env.local`. A revisão automática bloqueou a publicação da regra adicional. O contexto Docker exclui essas variantes. Confira os arquivos preparados para commit conforme o runbook.
- **Publicação dos rascunhos sociais.** Os textos que incluem resultados da API gratuita continuam aguardando confirmação de elegibilidade para divulgação promocional conforme os [termos da Open-Meteo](https://open-meteo.com/en/terms). A demonstração local usa uma fixture sintética.
- **Custo financeiro.** A medição local cobre tempo, CPU, memória e disco para uma fixture de 24 horas. O custo de energia depende de uma medição de consumo e da tarifa do ambiente.
