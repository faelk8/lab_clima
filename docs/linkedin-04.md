# Post 4/5 — Uma demonstração também precisa mostrar seus limites

**Status:** rascunho local. **Evidência:** F4-06 e F4-07 resumidas em `docs/learning-notes-f4.md` e `docs/demo.md`.

No ClimateWatch, conectei as tabelas Gold a um painel local com seleção de local e período, série diária de chuva, tabela de cobertura e um limiar explicitamente demonstrativo.

Para conferir o caminho ponta a ponta, usei uma fixture sintética de 24 horas. No Docker, o pipeline produziu uma linha Bronze, 24 observações Silver, uma Gold diária e 24 indicadores. O resultado mostrou 24,0 mm de chuva, temperatura média de 20,0 °C e cobertura 24/24. O teste repetiu o pipeline e comparou o snapshot, sem mudar os valores observados.

Isso mostra que o fluxo técnico pode ser reproduzido; não demonstra risco climático nem valida um limiar oficial. A entrada era sintética. Com produtos climáticos modelados, a cobertura precisa continuar visível, e uma janela incompleta reduz o que se pode concluir. O painel não emite alertas.

Uma interface de dados fica mais útil quando mostra também o que a cobertura permite concluir — e o que ainda não permite. Que limite você colocaria em destaque num painel climático?

#DataEngineering #Python #DataQuality #ClimateData

Rascunho local, não publicar antes de confirmar se o uso promocional pode empregar a API gratuita. [Roteiro da demo](demo.md); nenhum resultado ou imagem foi publicado.
