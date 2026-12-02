# Post 5/5 — Documentação também faz parte da reprodutibilidade

**Status:** rascunho local. **Evidência:** `docs/evidence-f5-04.md` e `docs/index.rst`.

Uma demonstração de dados só é fácil de repetir quando os passos, os contratos e as limitações podem ser encontrados. Fechei o portal do ClimateWatch com Sphinx: ele reúne guias em Markdown, ADRs, arquitetura com Mermaid e uma referência gerada a partir das docstrings Python.

O build estrito passou sem avisos. A checagem local conferiu 27 links e fragmentos, além de 13 símbolos documentados. Também travei 28 pacotes de documentação em um arquivo separado, para instalar esse grupo sem misturar as ferramentas de escrita com o runtime do laboratório.

O portal é local e orientado a estudo. Há uma limitação registrada: o HTML carrega o Mermaid por CDN, então os diagramas precisam de rede quando abertos no navegador. O painel e os dados continuam sendo executados separadamente em Docker.

Qual parte de um projeto você procura primeiro: o quickstart, a arquitetura ou a evidência dos testes?

#Documentation #Sphinx #DataEngineering #OpenSource

Rascunho local, não publicar antes de confirmar se o uso promocional pode empregar a API gratuita. A documentação não transforma este laboratório em um serviço de produção.
