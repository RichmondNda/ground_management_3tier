from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, Field
from pydantic import ConfigDict


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "token_type": "bearer",
                "expires_in": 900,
            }
        }
    )


class TokenPayload(BaseModel):
    sub: str
    exp: int
    scopes: List[str] = []


class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    # On assouplit volontairement le type d'email pour éviter les erreurs
    # de validation strictes côté Pydantic (ex: domaines spéciaux).
    email: Optional[str] = None
    nom: str = Field(..., min_length=1, max_length=100)
    role: str = "user"
    is_active: bool = True


class UserCreate(UserBase):
    password: str = Field(..., min_length=8, max_length=128)

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "username": "admin",
                "email": "admin@example.com",
                "nom": "Administrateur MEDD",
                "role": "admin",
                "is_active": True,
                "password": "MotDePasseSecurise123!",
            }
        }
    )


class UserUpdate(BaseModel):
    """Mise à jour partielle d'un utilisateur (mot de passe optionnel)."""
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    email: Optional[str] = None
    nom: Optional[str] = Field(None, min_length=1, max_length=100)
    role: Optional[str] = None
    is_active: Optional[bool] = None
    password: Optional[str] = Field(None, min_length=8, max_length=128)


class UserOut(UserBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class LoginRequest(BaseModel):
    username: str
    password: str

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "username": "admin",
                "password": "MotDePasseSecurise123!",
            }
        }
    )

