# Post 5/5 — Documentação também faz parte da reprodutibilidade

**Status:** rascunho local. **Evidência:** `docs/evidence-f5-04.md` e `docs/index.rst`.

Uma demonstração de dados só é fácil de repetir quando os passos, os contratos e as limitações podem ser encontrados. Fechei o portal do ClimateWatch com Sphinx: ele reúne guias em Markdown, ADRs, arquitetura com Mermaid e uma referência gerada a partir das docstrings Python.

O build estrito passou sem avisos. A checagem local conferiu 27 links e fragmentos, além de 13 símbolos documentados. Também fixei as versões das dependências de documentação em um arquivo separado, para instalar esse grupo sem misturar as ferramentas de escrita com o runtime do laboratório.

O portal pode ser lido offline. Os diagramas são SVGs locais, com as fontes Mermaid disponíveis para quem quiser estudar ou editar o fluxo. O painel e a transformação dos dados rodam separadamente em Docker.

Qual parte de um projeto você procura primeiro: o quickstart, a arquitetura ou a evidência dos testes?

#Documentation #Sphinx #DataEngineering #Docker

Rascunho local, não publicar antes de confirmar se o uso promocional pode empregar a API gratuita. A documentação não transforma este laboratório em um serviço de produção.
