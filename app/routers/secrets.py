from fastapi import APIRouter, HTTPException, Query, status
from sqlalchemy import or_, select

from app.dependencies import CurrentUser, DbSession
from app.models import Secret
from app.schemas import SecretCreate, SecretRead, SecretUpdate

router = APIRouter(prefix="/secrets", tags=["Secrets"])


@router.post("", response_model=SecretRead, status_code=status.HTTP_201_CREATED)
def create_secret(
    data: SecretCreate,
    current_user: CurrentUser,
    db: DbSession,
):
    secret = Secret(
        title=data.title,
        content=data.content,
        owner_id=current_user.id,
    )
    db.add(secret)
    db.commit()
    db.refresh(secret)
    return secret


@router.get("", response_model=list[SecretRead])
def get_my_secrets(
    current_user: CurrentUser,
    db: DbSession,
):
    secrets = db.scalars(
        select(Secret).where(Secret.owner_id == current_user.id)
    ).all()
    return secrets


# ВАЖНО: /search должен идти ДО /{secret_id}, иначе FastAPI воспримет слово "search" как ID
@router.get("/search", response_model=list[SecretRead])
def search_my_secrets(
    current_user: CurrentUser,
    db: DbSession,
    text: str = Query(..., min_length=1),
):
    pattern = f"%{text}%"
    secrets = db.scalars(
        select(Secret).where(
            Secret.owner_id == current_user.id,
            or_(
                Secret.title.ilike(pattern),
                Secret.content.ilike(pattern),
            ),
        )
    ).all()
    return secrets


@router.get("/{secret_id}", response_model=SecretRead)
def get_secret(
    secret_id: int,
    current_user: CurrentUser,
    db: DbSession,
):
    secret = db.scalar(
        select(Secret).where(
            Secret.id == secret_id,
            Secret.owner_id == current_user.id,
        )
    )
    if secret is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Secret not found",
        )
    return secret


@router.patch("/{secret_id}", response_model=SecretRead)
def update_secret(
    secret_id: int,
    data: SecretUpdate,
    current_user: CurrentUser,
    db: DbSession,
):
    secret = db.scalar(
        select(Secret).where(
            Secret.id == secret_id,
            Secret.owner_id == current_user.id,
        )
    )
    if secret is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Secret not found",
        )

    updates = data.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(secret, field, value)

    db.commit()
    db.refresh(secret)
    return secret


@router.delete("/{secret_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_secret(
    secret_id: int,
    current_user: CurrentUser,
    db: DbSession,
):
    secret = db.scalar(
        select(Secret).where(
            Secret.id == secret_id,
            Secret.owner_id == current_user.id,
        )
    )
    if secret is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Secret not found",
        )

    db.delete(secret)
    db.commit()
    return None
