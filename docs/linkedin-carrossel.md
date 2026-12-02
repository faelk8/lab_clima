# Carrossel — Do payload ao painel

**Status:** rascunho local, não publicado. Cinco slides para acompanhar a sequência dos posts e a demo offline.

## Slide 1 — O dado tem uma origem

**Título:** Do payload ao painel, com cada etapa visível
**Texto:** ClimateWatch é um laboratório de coleta e transformação climática histórica executado localmente em Docker.
**Visual:** Faixa com quatro etapas: API, raw, camadas Spark, painel.
**Evidência:** [fontes e escopo](sources-and-licenses.md).

## Slide 2 — Preservar antes de transformar

**Título:** Raw + manifesto
**Texto:** A resposta de origem é preservada com hash e parâmetros de coleta. A transformação pode ser repetida sem fazer outra chamada HTTP.
**Visual:** Payload JSON ao lado dos metadados do lote, sem mostrar dados pessoais ou segredo.
**Evidência:** resumo de F1-08 e F2-06 em [evidência editorial](evidence-f5-05.md).

## Slide 3 — Qualidade precisa ficar visível

**Título:** Bronze → Silver
**Texto:** Bronze mantém payload e proveniência. Silver valida arrays, unidades e campos; registros inválidos ganham flags e não somem silenciosamente.
**Visual:** Duas caixas de saída: observações aceitas e rejeições com motivo.
**Evidência:** [contratos](data-contracts.md) e [arquitetura](architecture.md).

## Slide 4 — Gold não é um alerta

**Título:** Agregados com cobertura
**Texto:** Gold organiza resultados diários e indicadores por local e fonte. A demonstração com 24 horários é sintética; um limiar didático não mede risco.
**Visual:** Série simples com legenda “fixture sintética” e cobertura 24/24.
**Evidência:** [notas da demo](learning-notes-f4.md) e [roteiro local](demo.md).

## Slide 5 — Reproduzir e inspecionar

**Título:** Docker, documentação e limites
**Texto:** O portal reúne guias, contratos, ADRs e docstrings. O build estrito passou; diagramas Mermaid no navegador ainda precisam de rede para acessar o CDN.
**Visual:** Página inicial do portal e comando `make docs`.
**CTA:** Leia a arquitetura e tente reproduzir o fluxo offline com a fixture.
**Evidência:** [portal](index.rst) e [evidência F5-04](evidence-f5-04.md).

**Nota editorial:** imagens do portal não foram capturadas; o visual descrito é uma orientação de montagem, não uma imagem existente nem uma validação visual. Não publicar antes de confirmar se o uso promocional pode empregar a API gratuita.
