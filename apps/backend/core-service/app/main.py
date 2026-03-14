from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .audit.router import router as audit_router
from .database import Base, engine
from .models.audit_log import AuditLog  # noqa: F401 — enregistre la table dans Base.metadata
from .auth.router import router as auth_router
from .config import get_settings
from .cotisations.router import router as cotisations_router
from .dashboard.router import router as dashboard_router
from .export.router import router as export_router
from .import_excel.router import router as import_router
from .participants.router import router as participants_router
from .relances.router import router as relances_router


settings = get_settings()

tags_metadata = [
    {
        "name": "audit",
        "description": "Journal des modifications (participants, cotisations, utilisateurs). Réservé aux administrateurs.",
    },
    {
        "name": "auth",
        "description": "Endpoints d’authentification et gestion des utilisateurs (login, tokens, création d’utilisateurs).",
    },
    {
        "name": "participants",
        "description": "CRUD des participants MEDD et consultation des informations de base.",
    },
    {
        "name": "cotisations",
        "description": "Gestion des cotisations mensuelles (création, mise à jour du statut payé / non payé).",
    },
    {
        "name": "dashboard",
        "description": "Tableau de bord : indicateurs (participants, terrains, encaissements, impayés, taux de recouvrement).",
    },
    {
        "name": "health",
        "description": "Vérification de l’état de santé de l’API.",
    },
]

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description=(
        "API core de gestion des participants et cotisations MEDD.\n\n"
        "Cette documentation fournit les endpoints principaux utilisés par le frontend Nuxt 3 "
        "pour la gestion des participants, des cotisations et de l’authentification."
    ),
    openapi_url="/api/v1/openapi.json",
    docs_url="/api/v1/docs",
    openapi_tags=tags_metadata,
)

cors_origins = [
    origin.strip()
    for origin in settings.cors_origins_raw.split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins or ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(audit_router, prefix="/api/v1")
app.include_router(auth_router, prefix="/api/v1")
app.include_router(dashboard_router, prefix="/api/v1")
app.include_router(export_router, prefix="/api/v1")
app.include_router(import_router, prefix="/api/v1")
app.include_router(participants_router, prefix="/api/v1")
app.include_router(relances_router, prefix="/api/v1")
app.include_router(cotisations_router, prefix="/api/v1")


@app.on_event("startup")
async def create_audit_table():
    """Crée la table audit_logs si elle n'existe pas."""
    async with engine.begin() as conn:
        await conn.run_sync(lambda sync_conn: AuditLog.__table__.create(sync_conn, checkfirst=True))


@app.get("/api/v1/health", tags=["health"], summary="Healthcheck", description="Retourne l’état de santé basique de l’API.")
async def health_check():
    return {"status": "ok"}

