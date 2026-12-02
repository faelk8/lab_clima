# Runbook de ingestão batch

## Preparar o ambiente Docker

Este repositório não mantém um serviço Compose em segundo plano: o serviço `climatewatch` tem comando padrão de ajuda da CLI e termina. Na raiz do projeto, confira as dependências de desenvolvimento, a configuração e o startup one-shot da imagem:

```bash
make setup
docker compose config --quiet
docker compose up --build
```

O último comando constrói e inicia o contêiner, mostra a ajuda e sai com código zero; não coleta dados nem publica porta. Para o SDP, use os alvos explícitos abaixo. UID/GID padrão do contêiner são `1000:1000`; em Linux com outros IDs, copie `.env.example` para `.env`, ajuste `CLIMATEWATCH_UID`/`CLIMATEWATCH_GID` e reconstrua a imagem. A configuração e `spark-pipeline.yml` são mounts de leitura; `data/` é persistente no host e gravável pelo contêiner.

## Checagens locais

Os grupos podem ser executados isoladamente:

```bash
make lint
make type
make test-unit
make test-contracts
make test-integration
make test-e2e
make coverage
```

`make test-integration` deixa em skip os testes opt-in de API e operações SDP com warehouse. `make test-e2e` constrói a imagem, usa fixture sintética num volume Docker isolado e remove esse volume ao finalizar. Veja [evidência F5-02](evidence-f5-02.md) para os resultados e os cinco opt-ins não executados.

## Encerramento e persistência

O dashboard iniciado pelo host encerra com `Ctrl+C`. Contêineres criados com `docker compose run --rm` são removidos ao terminar. Depois de `docker compose up`, encerre os recursos Compose do projeto com:

```bash
docker compose down
```

O comando não remove os bind mounts `data/raw`, `data/state` ou `data/warehouse`, nem imagens construídas. O Compose deste laboratório não declara volumes nomeados. Evite `docker compose down --volumes` e `docker volume prune` para limpeza de rotina; não são necessários para encerrar o serviço e podem remover dados de outros estudos.

Antes de apagar ou mover diretórios de `data/`, faça backup e confira manifestos, raw e tabelas persistidas. Os comandos de limpeza destrutiva não são executados pelo runbook.

## Coleta de uma janela

```bash
poetry run climatewatch-download --location-id br-sp-sao-paulo \
  --start 2026-10-01 --end 2026-10-07 \
  --variables temperature_2m,precipitation,relative_humidity_2m,wind_speed_10m
```

A saída bruta fica em `data/raw`; cache, manifesto e quarentena ficam no diretório local `data/` e são ignorados pelo Git. Não apague esses diretórios durante recuperação sem revisar o conteúdo.

## Backfill de três localidades

```bash
poetry run python scripts/backfill_weather.py \
  --start 2026-10-01 --end 2026-10-30 --max-days 7 --max-requests 30
```

Cada janela usa datas inclusivas. Limite default 7 dias, no máximo 30 requests na execução incluindo retries. Para simular sem API, use testes com cliente falso; backfill real é opt-in.

## Retomar falhas/interrupções

```bash
poetry run python scripts/resume_batches.py
```

Estados `running` remanescentes de encerramento abrupto e `failed` são reexecutados pelos parâmetros persistidos, incluindo coordenadas e fuso, no manifesto selecionado. O claim com lock por lote serializa retomada e execução ativa; se o processo morrer, o sistema operacional libera o lock e a nova execução pode recuperar o estado. Lotes concluídos são ignorados. Antes de nova tentativa, verifique rede, causa no manifesto e espaço em disco. Não remova raw nem cache para tentar resolver erro de contrato.

Uma execução de retomada compartilha um orçamento de no máximo 30 requests e 100 MiB entre todos os lotes, incluindo retries. Ajuste com `--max-requests` e `--max-total-bytes`; lotes que ficarem sem orçamento permanecem pendentes para outra execução. A leitura do corpo é limitada ao saldo restante mais um byte sentinela, necessário para detectar resposta acima do limite; esse byte também entra na contagem.

## Métricas e diagnóstico

Gere um resumo agregado local do manifesto dentro do contêiner de estudo:

```bash
docker compose run --build --rm climatewatch \
  python -m climatewatch.interfaces.batch_metrics --manifest /app/data/state/batches.json
```

O relatório inclui contagens por estado, tentativas e retries de lote, tentativas e retries HTTP observados, bytes conhecidos, duração observável e idade de backfill em dias. As fórmulas acompanham o JSON. Manifestos antigos sem esses campos permanecem sem medição; bytes podem ser recuperados do raw somente quando o arquivo ainda existe. A idade de backfill compara a data final inclusiva solicitada com a data UTC do relatório e não mede atraso operacional. Para atraso operacional seria necessário registrar uma agenda ou horário de publicação da fonte, que não faz parte deste laboratório.

A duração de uma falha explícita é registrada em `failed_execution_duration_seconds` enquanto o lote estiver em estado de falha. Uma nova tentativa substitui os horários da tentativa anterior. A duração de uma interrupção abrupta ou de um lote antigo sem horário de término permanece desconhecida.

`response_bytes` mede o corpo lido pela aplicação. Uma medição de tráfego total exigiria instrumentação no transporte.

As chamadas HTTP e os bytes recebidos acumulam as medições disponíveis das execuções de cada lote, inclusive após refresh. Os bytes raw descrevem o arquivo atualmente referenciado pelo manifesto. A consulta do relatório apenas lê o manifesto.

Para lotes legados com falha, o relatório usa o tamanho do arquivo disponível. O contador desse manifesto pode ter vindo de um raw anterior. As novas gravações associam o tamanho ao hash do raw que o originou.

## Falhas e recuperação

- HTTP 429: esperar `Retry-After`; o código repete até três tentativas e interrompe no orçamento.
- HTTP 5xx, timeout ou falha de conexão: backoff exponencial limitado; repetir a execução depois de verificar a disponibilidade.
- HTTP 4xx não recuperável: sem retry; revisar intervalo, parâmetros e variáveis.
- JSON válido mas contrato inválido: raw permanece no armazenamento, registro vai para `data/quarantine` e manifesto fica `failed` com referência ao raw. Corrigir código/contrato e retomar o mesmo lote.
- Interrupção de processo: manifesto mostra `running`; o comando de retomada consulta de novo. Escritas JSON usam temporário e rename atômico.
- Cobertura do backfill compara timestamps horários únicos normalizados com o intervalo esperado; duplicatas e horários extras são reportados separadamente e não compensam lacunas.
- Falha de disco: não marcar lote como concluído; libere espaço por procedimento manual, preservando raw existente, depois retome.
- Dados corrigidos pela fonte: `--force-refresh` no downloader ignora lote concluído; se a coleta falhar, a intenção fica no manifesto e a retomada também ignora o cache anterior. Conteúdo com novo hash é acrescentado em `versions`, sem apagar versão anterior.
- Raw removido de lote concluído: a próxima execução detecta a ausência, reabre o lote e consulta a origem ignorando o cache. O payload recuperado é gravado antes de voltar a `succeeded`; hash já registrado não cria uma versão duplicada.

O processo garante idempotência de arquivos com conteúdo igual, não exactly-once transacional entre API, cache, raw e manifesto.

## Reprocessar Bronze, Silver e Gold

```bash
make sdp-dry-run
make sdp-run
```

Os alvos inicializam o schema Hive `climatewatch_f3` com `CREATE DATABASE IF NOT EXISTS`. Ao chamar o CLI Spark diretamente em uma instalação vazia, execute `make sdp-init` primeiro. Execute as etapas em sequência para evitar acessar o metastore Derby por dois contêineres ao mesmo tempo.

O catálogo Hive e os dados do SDP persistem em `data/warehouse/f3` e `data/warehouse/sdp`. Preserve esses diretórios durante recuperação. O `run` relê os objetos raw com sidecar, aplica rejeições em `silver_rejected`, resolve revisões por instante de ingestão e recalcula Gold. Examine flags de qualidade antes de tentar corrigir a origem. Uma falha de schema ou de execução não deve levar à remoção dos objetos raw; corrija o dado ou transformação, valide com `dry-run` e repita `run`. O teste opt-in de replay verifica que a correção de um lote recalcula os agregados históricos.

## Executar as integrações opcionais

Bronze e replay escrevem fixtures e materializam tabelas no diretório do checkout em execução. Use uma cópia descartável com um projeto Compose próprio. Feche o dashboard antes de executar outras operações no mesmo catálogo.

```bash
copia=$(mktemp -d /tmp/climatewatch-optin.XXXXXXXX)
git archive HEAD | tar -x -C "$copia"
(
  set -e
  cd "$copia"
  sufixo=$(printf "%s" "${copia##*.}" | tr "[:upper:]" "[:lower:]")
  export COMPOSE_PROJECT_NAME="climatewatch-optin-$sufixo"
  trap 'docker compose down --rmi local' EXIT
  poetry sync
  make sdp-init
  CLIMATEWATCH_SDP_SMOKE=1 CLIMATEWATCH_SILVER_FIXTURES=1 \
    CLIMATEWATCH_F3_REPLAY=1 CLIMATEWATCH_F4_E2E=1 \
    poetry run pytest -q tests
)
```

O comando `git archive` usa o conteúdo do commit atual. O teste online consulta a API pública e pode ser executado separadamente com `CLIMATEWATCH_ONLINE=1 poetry run pytest -q tests/integration/test_weather_online.py`. Sua disponibilidade depende da rede e da fonte.

## Abrir o dashboard

Depois do `run` e quando houver tabelas Gold no warehouse local, publique a porta no loopback do host ao iniciar o contêiner:

```bash
docker compose run --rm --publish 127.0.0.1:8765:8765 climatewatch \
  python -m climatewatch.interfaces.dashboard --host 0.0.0.0 --port 8765
```

Abra <http://127.0.0.1:8765>. Esse `--publish` vale apenas para o contêiner iniciado pelo comando; o serviço Compose padrão não expõe portas. `Ctrl+C` encerra o dashboard e `--rm` remove o contêiner; o warehouse permanece no host. Como alternativa, `make dashboard` inicia o mesmo servidor pelo Poetry do host.

## Usuário e contexto do Docker local

O serviço Compose executa como usuário não-root. Por padrão usa UID/GID 1000; em Linux, copie `.env.example` para `.env` e ajuste `CLIMATEWATCH_UID` e `CLIMATEWATCH_GID` aos resultados de `id -u` e `id -g`. Recrie a imagem com `docker compose build` após alterar esses valores. Grupos já existentes na imagem são reutilizados; UID/GID zero, texto não numérico e zeros iniciais são recusados. A configuração e o pipeline são mounts somente leitura; `data/` é gravável para persistir raw e tabelas. O compose não publica portas. O `.dockerignore` permite apenas os arquivos de build/runtime explicitamente listados; dados, credenciais, testes e demais arquivos locais ficam fora do contexto. O opt-in Silver monta sua especificação de pipeline do host como somente leitura no container. O arquivo `.env.example` contém somente IDs, sem segredos.

Se estiver migrando dados criados por versões anteriores que rodavam como root, confira primeiro quais caminhos têm outro proprietário:

```bash
find data -maxdepth 4 ! -uid "$(id -u)" -printf '%u:%g %m %p\n'
```

Faça backup e inspecione o resultado. Somente se confirmar que os diretórios pertencem ao antigo contêiner do laboratório, ajuste sua propriedade ao usuário local; por exemplo, `sudo chown -R "$(id -u):$(id -g)" data`. Essa operação não é executada pelo Compose. Depois, confirme a escrita com `docker compose run --rm climatewatch sh -c 'id; test -w /app/data/warehouse'` antes de rodar o pipeline. Dados legados permanecem no host e não são apagados pela troca de usuário.

## Conferir o fluxo offline em Docker

```bash
CLIMATEWATCH_F4_E2E=1 poetry run pytest -q tests/e2e/test_offline_demo.py
poetry run pytest -q tests/contracts/test_architecture.py
```

O primeiro comando constrói uma imagem com os arquivos de código e configuração do teste, usa contêineres com `--network none` e cria um volume Docker vazio e exclusivo. A construção inicial pode precisar baixar dependências. A ingestão usa uma fixture sintética de 24 horas, o pipeline roda duas vezes e a consulta do painel usa somente o loopback dentro do contêiner. O teste espera uma linha Bronze, 24 observações Silver, uma linha Gold diária e 24 indicadores Gold. No painel, espera 24,0 mm de chuva, 20,0 °C de temperatura média e cobertura de 24/24 horas. O segundo comando verifica os imports do domínio sem iniciar Docker.

## Arquivos de ambiente e dependências

Use o arquivo local `.env` para configurar UID/GID. Antes de um commit, confira `git diff --cached --name-only` e mantenha arquivos de ambiente pessoais fora da seleção. O contexto Docker usa uma lista explícita de entradas. O Dockerfile fixa o digest Python e a versão do Poetry. O pacote Java continua vindo dos repositórios Debian no momento da construção.
