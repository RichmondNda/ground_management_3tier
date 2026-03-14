# MEDD – Utilisation avec Docker

Ce document décrit comment construire et exécuter l’application MEDD (frontend Nuxt + backend FastAPI) avec Docker et Docker Compose, ainsi que l’utilisation des images construites par GitHub Actions.

## Prérequis

- [Docker](https://docs.docker.com/get-docker/) (20.10+)
- [Docker Compose](https://docs.docker.com/compose/install/) (v2)

## Fichiers concernés

| Fichier | Rôle |
|--------|------|
| `apps/frontend/Dockerfile` | Image du frontend (Nuxt) – build multi-étapes |
| `apps/backend/core-service/Dockerfile` | Image du backend (FastAPI) |
| `docker-compose.yml` | Stack complète : frontend, backend, Postgres, Redis |
| `docker-compose.dev.yml` | Même stack, avec variables d’environnement de développement |

## Démarrage rapide (stack complète)

1. **Fichier d’environnement**

   À la racine du dépôt, créez un fichier `.env` (vous pouvez vous inspirer de `.env.example` s’il existe) :

   ```env
   POSTGRES_PASSWORD=meddpassword
   JWT_SECRET_KEY=votre-secret-jwt-long-et-securise
   ADMIN_USERNAME=admin
   ADMIN_PASSWORD=Admin123!
   ADMIN_EMAIL=admin@example.com
   ADMIN_NOM=Administrateur MEDD
   ```

2. **Lancer toute la stack**

   ```bash
   docker compose up -d
   ```

   - **Frontend** : http://localhost:3000  
   - **Backend (API)** : http://localhost:8000  
   - **Documentation OpenAPI** : http://localhost:8000/docs  

3. **Arrêter**

   ```bash
   docker compose down
   ```

   Pour supprimer aussi les volumes (base de données) :

   ```bash
   docker compose down -v
   ```

## Build des images en local

### Backend

```bash
docker build -t medd-core-service:latest ./apps/backend/core-service
```

### Frontend

L’URL de l’API est fixée au build. Par défaut : `http://localhost:8000/api/v1`.

```bash
docker build -t medd-frontend:latest ./apps/frontend
```

Avec une autre URL d’API (ex. production) :

```bash
docker build -t medd-frontend:latest \
  --build-arg NUXT_PUBLIC_API_BASE=https://api.example.com/api/v1 \
  ./apps/frontend
```

## Fichiers Compose

### `docker-compose.yml`

- Utilise les Dockerfiles du dépôt (`build`).
- Lance Postgres, Redis, `core-service` et le frontend.
- Adapté à un usage « production-like » local ou à des tests de la stack complète.

### `docker-compose.dev.yml`

- Même structure que `docker-compose.yml`, avec des réglages orientés développement (variables d’environnement, healthcheck Postgres sur la base `medd_core`).
- Utile pour développer en faisant tourner backend + BDD + Redis + frontend en conteneurs.

Exemple :

```bash
docker compose -f docker-compose.dev.yml up -d
```

## Variables d’environnement utiles

| Variable | Défaut | Description |
|----------|--------|-------------|
| `POSTGRES_PASSWORD` | `meddpassword` | Mot de passe Postgres (utilisateur `medd`) |
| `JWT_SECRET_KEY` | (dev) | Secret pour les tokens JWT |
| `ADMIN_USERNAME` | `admin` | Identifiant du compte admin créé au démarrage |
| `ADMIN_PASSWORD` | `Admin123!` | Mot de passe du compte admin |
| `ADMIN_EMAIL` | `admin@example.com` | Email du compte admin |
| `ADMIN_NOM` | `Administrateur MEDD` | Nom affiché de l’admin |
| `CORS_ORIGINS` | (défini dans compose) | Origines CORS autorisées pour l’API |

Pour le backend, la connexion à Postgres et Redis est déjà configurée dans les fichiers Compose (services `postgres` et `redis`).

## GitHub Actions – images GHCR

Le workflow **Build and push Docker images** (`.github/workflows/docker-build.yml`) :

- Se déclenche sur **push sur `main`**, sur **création de tag `v*`**, ou manuellement (`workflow_dispatch`).
- Construit les images **frontend** et **backend** et les pousse vers **GitHub Container Registry (GHCR)**.

### Noms des images

Après un push sur `main` (ou un tag), les images sont disponibles par exemple sous :

- `ghcr.io/<owner>/medd-frontend:latest` (et `main`, sha)
- `ghcr.io/<owner>/medd-core-service:latest` (et `main`, sha)

`<owner>` est le propriétaire du dépôt GitHub (organisation ou utilisateur).

En cas de tag (ex. `v1.0.0`), les images sont aussi taguées `v1.0.0`.

### Utiliser les images GHCR avec Compose

Pour utiliser les images construites par la CI au lieu de builder en local, vous pouvez créer un override ou un fichier Compose dédié.

Exemple `docker-compose.ci.yml` (à lancer avec `docker compose -f docker-compose.yml -f docker-compose.ci.yml up -d`) pour utiliser les images déjà construites par la CI :

```yaml
services:
  core-service:
    image: ghcr.io/<VOTRE_OWNER>/medd-core-service:latest

  frontend:
    image: ghcr.io/<VOTRE_OWNER>/medd-frontend:latest
```

Remplacez `<VOTRE_OWNER>` par le propriétaire du dépôt. Les services `postgres` et `redis` restent définis dans `docker-compose.yml` ; seules les images du backend et du frontend sont surchargées. Exécutez d’abord `docker compose -f docker-compose.yml -f docker-compose.ci.yml pull` pour récupérer les images, puis `up -d`. Pour tirer une image privée depuis GHCR, il faut se connecter :

```bash
echo $GITHUB_TOKEN | docker login ghcr.io -u <VOTRE_USER> --password-stdin
```

## Dépannage

- **Erreur d’authentification Postgres**  
  Si le mot de passe ou l’utilisateur a changé après une première création des volumes, supprimez les volumes puis relancez :

  ```bash
  docker compose down -v
  docker compose up -d
  ```

- **Frontend ne joint pas l’API**  
  Vérifiez que `NUXT_PUBLIC_API_BASE` (build du frontend) correspond à l’URL d’API utilisée par le **navigateur** (ex. `http://localhost:8000/api/v1` si vous accédez à l’app en `http://localhost:3000`).

- **Backend ne démarre pas**  
  Vérifiez que Postgres est bien « healthy » (`docker compose ps`) et que `postgres-init.sql` est monté (création des bases `medd_core`, etc.).
