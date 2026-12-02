# Notas de aprendizado — Fase 4

Estas notas complementam `docs/learning-notes.md`, que permanece fora do Git conforme uma regra local do `.gitignore`.

## Cobertura e interpretação

Na demonstração offline da F4-06, a entrada foi uma fixture sintética com 24 horários, 1,0 mm de precipitação por hora e 20,0 °C em todas as horas. O comando de validação foi `CLIMATEWATCH_F4_E2E=1 poetry run pytest -q tests/e2e/test_offline_demo.py`, seguido por `poetry run pytest -q tests/contracts/test_architecture.py`. O fluxo gerou uma linha Bronze, 24 observações Silver, uma Gold diária e 24 indicadores; duas execuções do pipeline preservaram o snapshot conferido. O painel respondeu no loopback do contêiner enquanto a rede externa estava desativada.

O valor diário de 24,0 mm e a cobertura 24/24 são resultados da fixture, não medições meteorológicas. O estado abaixo do limiar de demonstração de 50 mm testa somente a regra local configurada; não é alerta nem avaliação de risco. A cobertura deve acompanhar cada interpretação: o número de horas observadas pode reduzir a confiança no agregado e uma janela incompleta produz resultado inconclusivo no limiar.

O teste remove o volume temporário. Uma execução posterior capturou o painel em navegador pela porta publicada no host, conforme a [evidência de manutenção](evidence-ati-042.md). Assim, o exercício comprova a resposta HTTP e o conteúdo renderizado, mas não deixa o conjunto sintético pronto para uma demonstração manual posterior. O procedimento, os comandos e essa limitação estão em [demo.md](demo.md), e a evidência local da execução está em `docs/evidence/F4-06.md` (arquivo ignorado pelo Git).
