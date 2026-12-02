# Evidência F5-04 — Portal Sphinx

## Escopo

Portal Sphinx com guias Markdown, arquitetura e diagramas Mermaid, contratos,
ADRs, notas de aprendizado e referência autodoc da API pública usada no
laboratório. Os requisitos documentais estão fixados em
`docs/requirements-documentation.txt`.

## Validação

## Resultados

- `python docs/check_portal.py`: PASSOU; 27 links locais/fragments e 13 símbolos autodoc com docstrings.
- `/tmp/climatewatch-docs-venv-final/bin/python -m pip install -r docs/requirements-documentation.txt`: PASSOU em venv vazio, instalando o conjunto completo de dependências travadas.
- `PATH=/tmp/climatewatch-docs-venv-final/bin:$PATH make docs`: PASSOU; build Sphinx 9.1.1, MyST 5.2.0 e sphinxcontrib-mermaid 2.1.1 sem avisos, com `-W --keep-going`.
- O arquivo de requisitos lista versões fixadas de dependências diretas e transitivas, geradas do ambiente limpo usado para validar o build.
- A extensão Mermaid carrega o JavaScript do CDN no navegador; a limitação de renderização offline está registrada em `gap.md`.
- O HTML foi gerado em `/tmp/climatewatch-sphinx`; nenhum arquivo compilado foi adicionado ao repositório.

O índice Python disponível neste ambiente ainda não fornece Sphinx 9.2.0,
listado no PyPI em 2026-10-21. O portal fixa Sphinx 9.1.1, disponível no índice,
para que a instalação reproduzível possa ser validada aqui.

## Lacuna conhecida

As notas usam `docs/learning-notes-f5.md` porque `.gitignore` contém uma regra
preexistente para `docs/learning-notes.md`; nenhuma regra de ignore foi alterada.
