# syntax=docker/dockerfile:1
#
# memex for servers: `memex worker` (the default command) and `memex serve`, with the
# postgres and server extras, built from this checkout. Build from the repository root:
#
#   docker build -f deploy/Dockerfile -t memex .
#
# deploy/compose.yaml runs Postgres, one `memex serve` and several workers from it;
# docs/guides/docker.md explains both.

ARG PYTHON_VERSION=3.12

# ---------------------------------------------------------------- build
FROM python:${PYTHON_VERSION}-slim-bookworm AS build
COPY --from=ghcr.io/astral-sh/uv:0.12.5 /uv /usr/local/bin/uv

# The extras installed, space-separated (`workflow` is the Workflow tool's JavaScript
# engine, mini-racer).
ARG EXTRAS="postgres server workflow"

WORKDIR /src
# What the wheel and the lock need: the package, its metadata, and the workspace's
# other member (tui/, never installed here; uv reads it to use the lock).
COPY pyproject.toml uv.lock README.md LICENSE ./
COPY tui/pyproject.toml tui/pyproject.toml
COPY memex_code memex_code

ENV UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never
# The dependencies at their locked versions, then the wheel of this checkout.
RUN uv export --frozen --no-dev --package memex-code --no-emit-workspace --no-hashes \
        $(for e in $EXTRAS; do printf -- '--extra %s ' "$e"; done) -o /tmp/requirements.txt \
 && uv build --wheel --out-dir /tmp/dist \
 && uv venv /opt/memex \
 && uv pip install --python /opt/memex/bin/python --no-cache -r /tmp/requirements.txt \
 && uv pip install --python /opt/memex/bin/python --no-cache --no-deps /tmp/dist/memex_code-*.whl

# -------------------------------------------------------------- runtime
FROM python:${PYTHON_VERSION}-slim-bookworm

# git: what a coding agent works with; ripgrep: what the model's `Bash` searches reach
# for; bubblewrap: the Linux sandbox, which inside a container starts only with extra
# rights (docs/guides/docker.md), so it stays off by default: the container is the
# boundary. tini reaps the processes commands leave behind.
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
        bubblewrap ca-certificates git openssh-client procps ripgrep tini \
 && rm -rf /var/lib/apt/lists/*

ARG UID=1000
ARG GID=1000
RUN groupadd --gid "$GID" memex \
 && useradd --uid "$UID" --gid "$GID" --create-home --shell /bin/bash memex \
 && mkdir -p /workspace /home/memex/.memex \
 && chown memex:memex /workspace /home/memex/.memex \
 && chmod 700 /home/memex/.memex

COPY --from=build /opt/memex /opt/memex

ENV PATH=/opt/memex/bin:$PATH \
    PYTHONUNBUFFERED=1 \
    MEMEX_HOME=/home/memex/.memex

USER memex
WORKDIR /workspace
EXPOSE 8642

ENTRYPOINT ["tini", "--", "memex"]
CMD ["worker"]
