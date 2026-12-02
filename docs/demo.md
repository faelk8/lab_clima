# Demonstração local do ClimateWatch

Esta demonstração é para estudo local em Docker. Ela usa uma fixture sintética e não requer uma API climática durante a execução dos dados e do painel.

## Reproduzir o fluxo offline

Na raiz do repositório, execute:

```bash
CLIMATEWATCH_F4_E2E=1 poetry run pytest -q tests/e2e/test_offline_demo.py
poetry run pytest -q tests/contracts/test_architecture.py
```

O primeiro comando cria um contexto de build com os arquivos necessários, constrói a imagem e executa os contêineres com a rede externa desativada. O teste cria um volume Docker descartável, ingere uma fixture de 24 horas, roda o SDP duas vezes e consulta o painel HTTP dentro do contêiner pelo loopback. O volume é removido ao terminar. O build inicial pode baixar dependências.

O resultado sintético esperado é uma linha Bronze, 24 observações Silver, uma linha Gold diária e 24 indicadores. A tabela diária deve mostrar 24,0 mm, temperatura média de 20,0 °C e cobertura 24/24. A seção do limiar demonstra 24,0 mm abaixo de 50 mm com 24 horas de cobertura. O teste também consulta um período sem dados e confere a mensagem correspondente.

O teste automatizado remove seu volume ao terminar. A captura abaixo foi feita em uma execução separada com a mesma fixture, pelo navegador do host, usando uma porta Docker publicada no loopback. A validação da resposta HTTP e da linha renderizada está descrita no [runbook](runbook.md) e no código em [offline_demo.py](../tests/e2e/offline_demo.py).

![Painel local com chuva de 24 mm, temperatura de 20 °C e cobertura de 24 horas de São Paulo na fixture sintética](images/dashboard-sintetico.png)

Consulte [a medição do ensaio](evidence-ati-042.md) para saber como a captura e os valores foram verificados.

## Explorar um catálogo Gold já materializado

Se o catálogo local `data/warehouse/f3` já tiver sido gerado, inicie o painel na raiz do projeto:

```bash
docker compose run --rm --publish 127.0.0.1:8765:8765 climatewatch \
  python -m climatewatch.interfaces.dashboard --host 0.0.0.0 --port 8765
```

Abra <http://127.0.0.1:8765>. O painel abre com a primeira e a última data disponível da cidade. Ao trocar de cidade, os campos mostram o intervalo correspondente. Clique em **Aplicar filtros** para atualizar o gráfico de chuva, o resumo e os registros diários. A execução offline acima prepara sua própria fixture. Veja o [runbook](runbook.md) para comandos do pipeline e recuperação.

## Interpretação

Os valores usados na demonstração são sintéticos. Para dados reais já processados, o painel mostra agregações de produto climático modelado, não medições confirmadas por estações, previsão própria, risco ou alerta oficial. A cobertura horária informa quantas observações entraram no agregado; uma janela incompleta não sustenta a mesma conclusão de uma janela completa. Consulte [contratos de dados](data-contracts.md), [arquitetura](architecture.md) e as [notas da Fase 4](learning-notes-f4.md).

## Roteiro de vídeo — 45 segundos

O roteiro usa a fixture sintética e não exige chamada ao vivo nem gravação de navegador já existente. Os quadros indicados são instruções para uma gravação futura, não capturas já produzidas.

| Tempo | Quadro | Narração |
|---|---|---|
| 0–6 s | Título “ClimateWatch: laboratório local em Docker” e aviso “dados sintéticos” | “Este é o ClimateWatch, um laboratório para estudar coleta e transformação de dados climáticos históricos.” |
| 6–15 s | Diagrama da arquitetura: API explícita → raw com hash → Spark | “A coleta é uma ação explícita. O payload e os parâmetros ficam preservados para que a transformação possa ser repetida.” |
| 15–25 s | Destaque das camadas Bronze, Silver e Gold no DAG | “No Spark Declarative Pipelines, Bronze mantém a origem, Silver verifica o contrato e Gold reúne agregados para consulta.” |
| 25–35 s | Saída textual da demo offline com 24 horas e cobertura 24/24 | “A fixture sintética produziu 24 milímetros e cobertura completa. Esse número valida o fluxo de software, não um risco meteorológico.” |
| 35–45 s | Portal Sphinx e comando `make docs`; tela final com o CTA | “Guias, contratos e limites estão documentados. Consulte a arquitetura e tente repetir a demonstração offline.” |

**Fecho na tela:** “Estudo local em Docker · fixture sintética · não é previsão ou alerta oficial”. Rascunho local; nenhum vídeo foi gravado ou publicado.
