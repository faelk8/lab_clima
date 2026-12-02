# Manutenção do laboratório local

Esta revisão da Issue [#60](https://github.com/faelk8/lab_clima/issues/60) cobre a execução a partir de um catálogo vazio, o acesso pelo navegador, o portal offline, a configuração do runtime e a medição de falhas de ingestão.

## Ensaio com Docker e navegador

A imagem foi construída com `docker compose build climatewatch`. Em um volume Docker descartável, `tests/e2e/offline_demo.py prepare` criou o schema Hive e gravou uma fixture de 24 horas. O pipeline materializou o catálogo sem saída de rede. O dashboard foi iniciado em outro contêiner com uma porta dinâmica publicada em `127.0.0.1` e consultado via HTTP e Chromium. A página exibiu São Paulo, 24,0 mm, 20,0 °C e cobertura 24/24. A captura é parte do [guia de demonstração](demo.md).

| Recurso | Medição do ensaio |
|---|---:|
| Tempo de execução do SDP incluindo inicialização | 20 s |
| Maior CPU amostrada do contêiner SDP | 527,71% |
| Maior memória amostrada do contêiner SDP | 1,174 GiB |
| Memória do dashboard após a consulta no navegador | 680,6 MiB |
| Espaço ocupado no volume do ensaio | 4.524 KiB |
| Tamanho reportado por `docker image inspect` | 2.797.123.721 bytes |

Tempo medido na janela do processo Docker com amostragem por `docker stats --no-stream`. O percentual de CPU pode passar de 100% quando o contêiner usa vários núcleos. Os maiores valores amostrados podem ficar abaixo dos picos reais. O tamanho da imagem inclui camadas reaproveitáveis. Esses números descrevem um ensaio local com uma fixture pequena. A operação com backfills maiores requer nova medição.

## Documentação e escopo

O portal serve os quatro diagramas de arquitetura como SVG e inclui as respectivas fontes Mermaid. Para atualizar os diagramas, execute `mmdc -b white -i docs/diagrams/dag.mmd -o docs/diagrams/dag.svg` com Mermaid CLI 11.12.0 e Mermaid 11.17.2 e repita para as demais fontes alteradas. A instalação do Sphinx e a geração do portal não exigem Mermaid CLI.

As evidências F4-07 e F5 têm alternativas rastreáveis. A inspeção visual anterior aparece no guia atualizado e as notas da fase estão nas páginas [Fase 4](learning-notes-f4.md) e [Fase 5](learning-notes-f5.md). O projeto mantém o escopo de estudo local em Docker. O responsável escolheu manter o código sem licença por enquanto.

## Verificações locais

- `poetry check --lock` passou após a migração para `[project]`.
- Ruff passou e mypy conferiu 24 módulos. A execução focada de unitários e contratos passou com 62 testes.
- `make sdp-init` criou o schema em um checkout descartável com catálogo vazio.
- `make docs` passou com avisos tratados como erros. A checagem conferiu 93 links e fragmentos, 13 símbolos, cinco posts, cinco slides e o roteiro de 45 segundos. Um Chromium com rede desativada abriu a página HTML local e carregou os quatro SVGs.
- O volume e os contêineres usados na captura foram removidos ao término do ensaio.
- A suíte completa passou com **82 testes e nenhum skip** em 203,15 s, incluindo a consulta real à API. A execução usou um checkout descartável com as variáveis `CLIMATEWATCH_SDP_SMOKE`, `CLIMATEWATCH_SILVER_FIXTURES`, `CLIMATEWATCH_F3_REPLAY`, `CLIMATEWATCH_ONLINE` e `CLIMATEWATCH_F4_E2E` definidas como `1`. A primeira execução havia falhado na consulta Bronze por usar tabela sem schema. A repetição usou o nome qualificado.
- A cobertura da suíte padrão foi de **86%** com branches, com 76 testes aprovados e cinco opt-ins pulados. A medição cobre o processo pytest e exclui subprocessos Spark.
- `bash -n` validou os 20 blocos Bash dos guias revisados.

## Validação no GitHub

A [execução manual](https://github.com/faelk8/lab_clima/actions/runs/46988853218) do commit `9b27376` passou, incluindo o E2E Docker offline. A correção posterior do opt-in Bronze foi validada na suíte completa local. O primeiro disparo havia falhado no lint após o Ruff passar a inferir Python 3.12 dos metadados migrados. Os ajustes de compatibilidade do Ruff foram aplicados antes da execução aprovada.
