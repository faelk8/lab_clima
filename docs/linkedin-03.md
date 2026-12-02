# Post 3/5 — Declarar o fluxo também é explicar dependências

**Status:** rascunho local. **Evidência:** aceite F3-08; arquitetura em `docs/architecture.md`.

Uma pipeline declarativa deixa visível de onde cada tabela depende. No ClimateWatch, os objetos raw entram na camada Bronze com sua proveniência; a Silver expande os horários, verifica o contrato e separa linhas rejeitadas; a Gold organiza agregados diários e indicadores para consulta.

Na validação local da Fase 3, o `dry-run` encontrou as bibliotecas SQL e o `run` completou as oito visões declaradas. O Spark SDP executou no contêiner Docker, sem acoplar a transformação a uma nova chamada HTTP. A API e a persistência raw continuam sendo etapas explícitas do laboratório.

Essa checagem confirma que o grafo pode ser construído e materializado no ambiente estudado. Não é uma comparação de velocidade, uma prova de qualidade da previsão ou um resultado de produção. A arquitetura registra as camadas, campos e limites para que outra pessoa possa inspecionar o caminho.

Ao revisar uma pipeline, você prefere começar pelo DAG ou pelo contrato das tabelas?

#ApacheSpark #DataEngineering #SQL #Python

Rascunho local, não publicar antes de confirmar se o uso promocional pode empregar a API gratuita. Nenhum ganho de performance foi medido.
