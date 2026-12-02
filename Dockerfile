FROM python:3.12-slim-bookworm@sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64
ENV JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64 PATH="/usr/lib/jvm/java-17-openjdk-amd64/bin:${PATH}" PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN apt-get update && apt-get install -y --no-install-recommends openjdk-17-jre-headless && rm -rf /var/lib/apt/lists/*
ARG APP_UID=1000
ARG APP_GID=1000
RUN case "${APP_UID}" in \
        ''|0*|*[!0-9]*) echo "APP_UID deve ser inteiro positivo sem zero inicial" >&2; exit 1 ;; \
    esac \
    && case "${APP_GID}" in \
        ''|0*|*[!0-9]*) echo "APP_GID deve ser inteiro positivo sem zero inicial" >&2; exit 1 ;; \
    esac \
    && if getent passwd "${APP_UID}" >/dev/null; then \
        echo "APP_UID ${APP_UID} já existe na imagem base" >&2; exit 1; \
    fi \
    && if ! getent group "${APP_GID}" >/dev/null; then \
        groupadd --gid "${APP_GID}" climatewatch; \
    fi \
    && useradd --uid "${APP_UID}" --gid "${APP_GID}" --create-home \
        --shell /usr/sbin/nologin climatewatch
WORKDIR /app
COPY pyproject.toml poetry.lock ./
RUN pip install --no-cache-dir poetry==2.3.4 && poetry config virtualenvs.create false
RUN poetry install --only main --no-root
COPY . .
RUN poetry install --only main
RUN chown -R "${APP_UID}:${APP_GID}" /app
USER ${APP_UID}:${APP_GID}
CMD ["python", "-m", "climatewatch.interfaces.cli", "--help"]
