.PHONY: setup lint type test-unit test-contracts test-integration test-e2e test test-all coverage sdp-init sdp-dry-run sdp-run dashboard docs

setup:
	poetry sync

lint:
	poetry run ruff check src tests

type:
	poetry run mypy src

test-unit:
	poetry run pytest -q tests/unit

test-contracts:
	poetry run pytest -q tests/contracts

test-integration:
	poetry run pytest -q tests/integration

test-e2e:
	CLIMATEWATCH_F4_E2E=1 poetry run pytest -q tests/e2e

test: test-unit test-contracts test-integration

test-all: lint type test test-e2e

coverage:
	poetry run pytest -q --cov=climatewatch --cov-branch --cov-report=term-missing --cov-report=xml:coverage.xml tests/unit tests/contracts tests/integration

sdp-init:
	docker compose run --build --rm climatewatch python -c 'from pyspark.sql import SparkSession; spark = SparkSession.builder.enableHiveSupport().getOrCreate(); spark.sql("CREATE DATABASE IF NOT EXISTS climatewatch_f3"); spark.stop()'

sdp-dry-run: sdp-init
	docker compose run --rm climatewatch spark-pipelines dry-run --spec /app/spark-pipeline.yml

sdp-run: sdp-init
	docker compose run --rm climatewatch spark-pipelines run --spec /app/spark-pipeline.yml

dashboard:
	poetry run climatewatch-dashboard

docs:
	python docs/check_portal.py
	python docs/check_social_drafts.py
	sphinx-build -E -a -W --keep-going -b html docs /tmp/climatewatch-sphinx
