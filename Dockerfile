FROM ghcr.io/astral-sh/uv:python3.14-trixie-slim AS buildbox

RUN apt-get update && apt-get install -y curl gnupg2 git gcc
# Microsoft signs its Debian 13 repo with the 2025 key, not the older microsoft.asc.
RUN curl -sSL https://packages.microsoft.com/keys/microsoft-2025.asc | gpg --dearmor -o /usr/share/keyrings/microsoft-prod.gpg
# The Debian 13 repo file already points `signed-by` at the keyring above.
RUN curl -sSL https://packages.microsoft.com/config/debian/13/prod.list \
    > /etc/apt/sources.list.d/mssql-release.list
RUN apt-get update \
    && apt-get install -y -V openssh-client \
    && apt-get install -y -V tesseract-ocr \
    && apt-get install -y -V unixodbc-dev \
    && ACCEPT_EULA=Y apt-get install -y msodbcsql18
# Set up SSH
RUN mkdir -p ~/.ssh && ssh-keyscan github.com >> ~/.ssh/known_hosts

ENV PYTHONFAULTHANDLER=1 \
      PYTHONUNBUFFERED=1 \
      PYTHONHASHSEED=random

WORKDIR /code

# Copy dependency manifests
COPY uv.lock pyproject.toml README.md /code/

# Install dependencies
RUN uv sync --locked
# Pre-load encodings from tiktoken since download is not available in most environments
RUN uv run python -c 'import tiktoken; [tiktoken.get_encoding(enc) for enc in ["cl100k_base", "o200k_base"]]'

# Copy app code
COPY alembic.ini /code/
COPY alembic/ /code/alembic
COPY app/ /code/app
COPY cli/ /code/cli
COPY terraform/ /code/terraform

# Set up default config file
COPY config.toml /config/
ENV CONFIG_PATH=/config/config.toml

ENTRYPOINT [ "uv", "run", "python", "-m", "cli" ]
CMD [ "api", "--host", "0.0.0.0", "--port", "8000", "--workers", "1", "--proxy-headers" ]
