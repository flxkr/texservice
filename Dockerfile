# syntax=docker/dockerfile:1.7

# --- Stage 1: build the Python venv with uv -----------------------------------
FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim AS builder

WORKDIR /app
ENV UV_LINK_MODE=copy \
    UV_COMPILE_BYTECODE=1 \
    UV_PYTHON_DOWNLOADS=never

COPY pyproject.toml uv.lock ./
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-install-project --no-dev

COPY src ./src
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev


# --- Stage 2: lean runtime with TeX Live --------------------------------------
FROM python:3.12-slim-bookworm

# TeX Live: only what altacv + moderncv need.
#   xetex          -> xelatex (altacv uses it)
#   latex-recommended + latex-extra -> paracol, moderncv, fontawesome5, pdfx, accsupp,
#                                       xparse, etoolbox, hyperref, geometry, ms, iftex
#   fonts-recommended + fonts-extra -> lmodern, FontAwesome OTF, marvosym
#   latexmk        -> our build driver
# Skipped on purpose: bibtex-extra/biber (publications are rendered inline, no biblatex run).
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      texlive-xetex \
      texlive-latex-recommended \
      texlive-latex-extra \
      texlive-fonts-recommended \
      texlive-fonts-extra \
      latexmk \
      lmodern \
 && apt-get clean \
 && rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/* /usr/share/doc/* /usr/share/man/*

WORKDIR /app
COPY --from=builder /app/.venv /app/.venv
COPY src ./src
COPY templates ./templates

ENV PATH="/app/.venv/bin:${PATH}" \
    PYTHONUNBUFFERED=1

RUN groupadd --system app && useradd --system --gid app --home /app app \
 && chown -R app:app /app
USER app

EXPOSE 8000
CMD ["uvicorn", "texservice.app:app", "--host", "0.0.0.0", "--port", "8000"]
