Referência da API Python
========================

Os módulos de domínio são Python puro e podem ser estudados sem iniciar Spark.
As interfaces e os adaptadores abaixo descrevem os pontos públicos mais usados.

Domínio
-------

.. automodule:: climatewatch.domain.weather
   :members: ContractError, Location, WeatherRecord, parse_hourly_payload

.. automodule:: climatewatch.domain.thresholds
   :members: ThresholdState, ThresholdResult, evaluate_precipitation_threshold

Aplicação
---------

.. automodule:: climatewatch.application.windows
   :members: DateWindow, plan_windows

.. automodule:: climatewatch.application.download
   :members: download_weather

Persistência e consulta
-----------------------

.. automodule:: climatewatch.infrastructure.raw_store
   :members: RawStore

O adaptador `GoldReader` usa PySpark e pode ser consultado em
`gold_reader.py <https://github.com/faelk8/lab_clima/blob/main/src/climatewatch/infrastructure/gold_reader.py>`_.
O runtime SDP e essa integração são descritos em :doc:`architecture`.

Interfaces
----------

.. automodule:: climatewatch.interfaces.cli
   :members: load_locations, main

O servidor do dashboard também depende do runtime PySpark local e está descrito
em :doc:`runbook`.
