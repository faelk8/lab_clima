# Post 4/5 — Uma demonstração também precisa mostrar seus limites

**Status: RASCUNHO LOCAL — não publicado.** Este arquivo fica em `docs/linkedin-04.md` porque `.gitignore` exclui o diretório `docs/linkedin`.

Na Fase 4 do ClimateWatch, conectei as tabelas Gold a um painel local com seleção de local e período, série diária de chuva, tabela de cobertura e um limiar explicitamente demonstrativo.

Para validar o caminho de ponta a ponta, usei uma fixture sintética de 24 horas. No Docker, com a rede externa desativada durante a execução dos dados, o pipeline produziu uma linha Bronze, 24 observações Silver, uma linha Gold diária e 24 indicadores. A tela conferida pelo teste mostrou 24,0 mm, temperatura média de 20,0 °C e cobertura 24/24. A ingestão e o pipeline foram repetidos e o snapshot permaneceu igual.

Esse resultado mostra que o fluxo técnico pode ser reproduzido; não demonstra risco climático nem valida um limiar oficial. A série usada é sintética. Com dados do produto climático, cobertura incompleta precisa permanecer visível e a análise representa dados modelados, não confirmação por estação. O painel não emite alertas.

Roteiro e comandos: [docs/demo.md](demo.md). Código do fluxo offline: [tests/e2e/offline_demo.py](../tests/e2e/offline_demo.py) e [test_offline_demo.py](../tests/e2e/test_offline_demo.py). Registro da entrega: [Issue #44](https://github.com/faelk8/lab_clima/issues/44), dependente da F4-06, [PR #43](https://github.com/faelk8/lab_clima/pull/43). A validação local da F4-06 está registrada em `docs/evidence/F4-06.md`; esse diretório é ignorado pelo Git.

Uma interface de dados fica mais útil quando mostra também o que a cobertura permite concluir — e o que ainda não permite.

#DataEngineering #Python #DataQuality #ClimateData

Antes de qualquer publicação, revisar os termos e a atribuição da fonte conforme [sources-and-licenses.md](sources-and-licenses.md). Este rascunho ainda não foi publicado.
