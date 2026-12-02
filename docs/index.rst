ClimateWatch — portal de documentação
=====================================

O ClimateWatch é um laboratório didático de dados climáticos históricos. Ele
roda localmente em Docker para praticar coleta batch, contratos de dados e
Apache Spark Declarative Pipelines (SDP). Não é previsão, serviço de produção,
risco ou alerta oficial.

.. toctree::
   :maxdepth: 2
   :caption: Guias e arquitetura

   architecture
   runbook
   demo
   data-contracts
   sources-and-licenses
   pendencias
   learning-notes-f4
   learning-notes-f5

.. toctree::
   :maxdepth: 1
   :caption: Evidências de conclusão F5

   evidence-f5-01
   evidence-f5-02
   evidence-f5-03
   evidence-f5-04
   evidence-f5-05
   evidence-f5-06
   evidence-f5-07
   evidence-ati-042
   plan-f5

.. toctree::
   :maxdepth: 1
   :caption: Decisões de arquitetura

   adr/0001-batch
   adr/0002-sdp-runtime
   adr/0003-storage
   adr/0004-time-contract

.. toctree::
   :maxdepth: 1
   :caption: API Python

   api

Comece pelo `README do repositório <https://github.com/faelk8/lab_clima/blob/main/README.md>`_,
que descreve os requisitos, comandos Docker e rotina offline. A referência acima
organiza as decisões e os contratos usados pelo laboratório.
