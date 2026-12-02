# Notas de aprendizado — F5

## Documentação gerada a partir das fontes

Sphinx organiza os guias Markdown existentes sem exigir que eles sejam
reescritos em reStructuredText. MyST mantém a sintaxe Markdown e os diagramas de arquitetura usam SVGs locais gerados a partir das fontes Mermaid. `autodoc` importa
módulos do domínio e da aplicação para gerar a referência junto das docstrings,
por isso a API documentada deve continuar leve e sem efeitos colaterais na
importação.

## Build reproduzível

Instale as versões fixadas em `requirements-documentation.txt` e execute, na
raiz do repositório:

```bash
sphinx-build -E -a -W --keep-going -b html docs /tmp/climatewatch-sphinx
```

O alvo `make docs` executa também `python docs/check_portal.py`, que confere
destinos e fragmentos Markdown locais e verifica docstrings dos símbolos do
autodoc.

O build é local e não altera o runtime Docker do projeto. O diretório em `/tmp`
evita adicionar arquivos HTML gerados ao repositório.
