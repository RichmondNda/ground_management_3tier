from typing import List

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from ..audit.service import log_audit
from ..config import get_settings
from ..database import get_db_session
from ..models.user import User
from ..schemas.auth import LoginRequest, Token, UserCreate, UserOut, UserUpdate
from .security import (
    create_access_token,
    create_refresh_token,
    decode_refresh_token,
    get_current_admin,
    get_current_user,
    get_password_hash,
    verify_password,
)


router = APIRouter(prefix="/auth", tags=["auth"])


def _set_refresh_cookie(response: Response, refresh_token: str) -> None:
    settings = get_settings()
    max_age = settings.refresh_token_expire_days * 24 * 3600
    response.set_cookie(
        key=settings.refresh_cookie_name,
        value=refresh_token,
        max_age=max_age,
        httponly=True,
        secure=settings.refresh_cookie_secure,
        samesite=settings.refresh_cookie_same_site,
        path="/api/v1/auth",
    )


def _clear_refresh_cookie(response: Response) -> None:
    settings = get_settings()
    response.delete_cookie(
        key=settings.refresh_cookie_name,
        path="/api/v1/auth",
    )


@router.post(
    "/login",
    response_model=Token,
    summary="Connexion utilisateur",
    description="Authentifie par username/password, retourne un access token et pose un cookie HttpOnly pour le refresh.",
)
async def login(
    response: Response,
    form_data: OAuth2PasswordRequestForm = Depends(),
    session: AsyncSession = Depends(get_db_session),
):
    stmt = select(User).where(User.username == form_data.username)
    result = await session.execute(stmt)
    user = result.scalar_one_or_none()
    if not user or not verify_password(form_data.password, user.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect username or password")
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Inactive user")

    token_data = create_access_token(str(user.id), scopes=[user.role])
    refresh_token = create_refresh_token(str(user.id))
    _set_refresh_cookie(response, refresh_token)
    return Token(access_token=token_data["access_token"], expires_in=token_data["expires_in"])


@router.post(
    "/refresh",
    response_model=Token,
    summary="Rafraîchir l’access token",
    description="Lit le refresh token depuis le cookie HttpOnly et retourne un nouvel access token.",
)
async def refresh(
    request: Request,
    response: Response,
    session: AsyncSession = Depends(get_db_session),
):
    settings = get_settings()
    refresh_token = request.cookies.get(settings.refresh_cookie_name)
    if not refresh_token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing refresh token")

    try:
        payload = decode_refresh_token(refresh_token)
    except ValueError:
        _clear_refresh_cookie(response)
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")

    user_id = payload.get("sub")
    stmt = select(User).where(User.id == user_id)
    result = await session.execute(stmt)
    user = result.scalar_one_or_none()
    if not user or not user.is_active:
        _clear_refresh_cookie(response)
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found or inactive")

    token_data = create_access_token(str(user.id), scopes=[user.role])
    return Token(access_token=token_data["access_token"], expires_in=token_data["expires_in"])


@router.post(
    "/logout",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Déconnexion",
    description="Supprime le cookie de refresh token.",
)
async def logout(response: Response):
    _clear_refresh_cookie(response)
    return None


@router.get(
    "/me",
    response_model=UserOut,
    summary="Profil de l’utilisateur courant",
    description="Retourne les informations de l’utilisateur authentifié à partir du token JWT.",
)
async def read_current_user(current_user: User = Depends(get_current_user)) -> UserOut:
    return current_user


@router.post(
    "/users",
    response_model=UserOut,
    status_code=status.HTTP_201_CREATED,
    summary="Créer un utilisateur (admin seulement)",
)
async def create_user(
    payload: UserCreate,
    session: AsyncSession = Depends(get_db_session),
    admin: User = Depends(get_current_admin),
):
    stmt = select(User).where(User.username == payload.username)
    result = await session.execute(stmt)
    if result.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username already exists")

    user = User(
        username=payload.username,
        email=payload.email,
        password=get_password_hash(payload.password),
        nom=payload.nom,
        role=payload.role,
        is_active=payload.is_active,
    )
    session.add(user)
    await session.flush()
    await log_audit(
        session,
        admin.id,
        "create",
        "user",
        str(user.id),
        f"Utilisateur {payload.username} créé",
        details={"username": payload.username, "role": payload.role},
    )
    await session.commit()
    await session.refresh(user)
    return user


@router.get(
    "/users",
    response_model=List[UserOut],
    summary="Lister les utilisateurs (admin seulement)",
)
async def list_users(
    session: AsyncSession = Depends(get_db_session),
    admin: User = Depends(get_current_admin),
) -> list[UserOut]:
    result = await session.execute(select(User).order_by(User.username))
    return result.scalars().all()


@router.get(
    "/users/{user_id}",
    response_model=UserOut,
    summary="Détail d’un utilisateur (admin seulement)",
)
async def get_user(
    user_id: str,
    session: AsyncSession = Depends(get_db_session),
    admin: User = Depends(get_current_admin),
) -> UserOut:
    user = await session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user


@router.put(
    "/users/{user_id}",
    response_model=UserOut,
    summary="Modifier un utilisateur (admin seulement)",
)
async def update_user(
    user_id: str,
    payload: UserUpdate,
    session: AsyncSession = Depends(get_db_session),
    admin: User = Depends(get_current_admin),
) -> UserOut:
    user = await session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    data = payload.model_dump(exclude_unset=True)
    if str(admin.id) == str(user_id) and data.get("is_active") is False:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Vous ne pouvez pas désactiver votre propre compte.",
        )
    if "password" in data:
        data["password"] = get_password_hash(data["password"])
    if "username" in data:
        stmt = select(User).where(User.username == data["username"], User.id != user.id)
        if (await session.execute(stmt)).first():
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username already exists")
    for field, value in data.items():
        setattr(user, field, value)
    await session.flush()
    await log_audit(
        session,
        admin.id,
        "update",
        "user",
        str(user_id),
        f"Utilisateur {user.username} modifié",
        details={"updated_fields": list(data.keys())},
    )
    await session.commit()
    await session.refresh(user)
    return user


@router.delete(
    "/users/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Supprimer un utilisateur (admin seulement)",
)
async def delete_user(
    user_id: str,
    session: AsyncSession = Depends(get_db_session),
    admin: User = Depends(get_current_admin),
) -> None:
    user = await session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    if str(admin.id) == str(user_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Vous ne pouvez pas supprimer votre propre compte.",
        )
    username = user.username
    await log_audit(
        session,
        admin.id,
        "delete",
        "user",
        str(user_id),
        f"Utilisateur {username} supprimé",
        details={"username": username},
    )
    await session.delete(user)
    await session.commit()
    return None

