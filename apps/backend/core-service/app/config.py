from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "MEDD Core Service"
    environment: str = Field("development", validation_alias="ENVIRONMENT")

    database_url: str = Field(..., validation_alias="DATABASE_URL")
    redis_url: str = Field(..., validation_alias="REDIS_URL")

    # Pour le développement, on utilise HS256 avec un secret partagé simple.
    # En production, remplacer par des clés RSA et un algorithme asymétrique.
    jwt_secret_key: str = Field("change-me", validation_alias="JWT_SECRET_KEY")
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 7

    # Cookie refresh token (HttpOnly, sécurisé)
    refresh_cookie_name: str = Field("medd_refresh_token", validation_alias="REFRESH_COOKIE_NAME")
    refresh_cookie_secure: bool = Field(False, validation_alias="REFRESH_COOKIE_SECURE")  # True en HTTPS
    refresh_cookie_same_site: str = Field("lax", validation_alias="REFRESH_COOKIE_SAME_SITE")  # lax ou strict

    # On lit les origines CORS comme une simple chaîne séparée par des virgules
    # pour éviter les problèmes de parsing JSON dans le .env.
    cors_origins_raw: str = Field("", validation_alias="CORS_ORIGINS")

    # Cotisations : prix par terrain par mois (pour calculs dashboard / génération)
    prix_terrain_mois: float = Field(5000.0, validation_alias="PRIX_TERRAIN_MOIS")
    cotisation_min: float = Field(0.0, validation_alias="COTISATION_MIN")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


@lru_cache
def get_settings() -> Settings:
    return Settings()

