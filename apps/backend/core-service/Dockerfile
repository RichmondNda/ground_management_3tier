FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=off \
    PIP_DISABLE_PIP_VERSION_CHECK=on \
    PIP_DEFAULT_TIMEOUT=100

WORKDIR /app

# Dépendances système (Postgres, WeasyPrint)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    libffi-dev \
    libpango-1.0-0 \
    libpangoft2-1.0-0 \
    libpangocairo-1.0-0 \
    libcairo2 \
    && rm -rf /var/lib/apt/lists/*

# Copier la config Python et le code
COPY pyproject.toml ./
COPY app ./app
COPY scripts ./scripts

# Installer les dépendances (runtime uniquement)
RUN pip install --upgrade pip && \
    pip install .

EXPOSE 8000

ENV ENVIRONMENT=production

# Au démarrage du conteneur, créer les tables puis séeder l'admin, puis lancer l'API
CMD ["sh", "-c", "python -m scripts.create_tables && python -m scripts.seed_admin && uvicorn app.main:app --host 0.0.0.0 --port 8000"]

