FROM python:3.12-slim-bookworm
ENV JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64 PATH="/usr/lib/jvm/java-17-openjdk-amd64/bin:${PATH}" PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN apt-get update && apt-get install -y --no-install-recommends openjdk-17-jre-headless && rm -rf /var/lib/apt/lists/*
ARG APP_UID=1000
ARG APP_GID=1000
RUN groupadd --gid "${APP_GID}" climatewatch \
    && useradd --uid "${APP_UID}" --gid "${APP_GID}" --create-home \
        --shell /usr/sbin/nologin climatewatch
WORKDIR /app
COPY pyproject.toml poetry.lock* ./
RUN pip install --no-cache-dir poetry && poetry config virtualenvs.create false
RUN poetry install --only main --no-root
COPY . .
RUN poetry install --only main
RUN chown -R "${APP_UID}:${APP_GID}" /app
USER ${APP_UID}:${APP_GID}
CMD ["python", "-m", "climatewatch.interfaces.cli", "--help"]
