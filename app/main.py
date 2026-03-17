from fastapi import FastAPI, Depends, Query, HTTPException, status
from typing import Annotated, Optional
from sqlalchemy.ext.asyncio import AsyncSession

from app.lifespan import lifespan
from app import models, schemas
from app.dependencies import get_db_session
from app.services import (
    create_listing, get_listing_by_id, update_listing, delete_listing, search_listings,
    create_user, get_user_by_id, update_user, delete_user
)
from app.auth import (
    get_current_user_optional, get_current_user_required,
    verify_password, create_access_token
)

app = FastAPI(
    title="Marketplace Service",
    description="Service for buying/selling listings with user management",
    version="0.2.0",
    lifespan=lifespan
)

SessionDep = Annotated[AsyncSession, Depends(get_db_session)]
CurrentUserOptional = Annotated[Optional[models.User], Depends(get_current_user_optional)]
CurrentUserRequired = Annotated[models.User, Depends(get_current_user_required)]

@app.post("/login", response_model=schemas.Token)
async def login(
    login_data: schemas.LoginData,
    session: SessionDep
):
    """Вход в систему: получение JWT токена (срок 48 часов)."""
    from sqlalchemy import select
    result = await session.execute(select(models.User).where(models.User.username == login_data.username))
    user = result.scalar_one_or_none()
    if not user or not verify_password(login_data.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    token = create_access_token({"sub": str(user.id)})
    return schemas.Token(access_token=token)

@app.post("/user", response_model=schemas.UserResponse, status_code=201)
async def create_user_endpoint(
    user_data: schemas.UserCreate,
    session: SessionDep
):
    """Создание нового пользователя (доступно всем)."""
    user = await create_user(session, user_data)
    return user

@app.get("/user/{user_id}", response_model=schemas.UserResponse)
async def get_user(
    user_id: int,
    session: SessionDep
):
    """Получение пользователя по ID (доступно всем)."""
    user = await get_user_by_id(session, user_id)
    return user

@app.patch("/user/{user_id}", response_model=schemas.UserResponse)
async def update_user_endpoint(
    user_id: int,
    user_update: schemas.UserUpdate,
    session: SessionDep,
    current_user: CurrentUserRequired
):
    """Обновление данных пользователя (только сам пользователь или админ)."""
    user = await update_user(session, user_id, user_update, current_user)
    return user

@app.delete("/user/{user_id}", response_model=schemas.OKResponse)
async def delete_user_endpoint(
    user_id: int,
    session: SessionDep,
    current_user: CurrentUserRequired
):
    """Удаление пользователя (только сам пользователь или админ)."""
    await delete_user(session, user_id, current_user)
    return schemas.OKResponse()

@app.post("/advertisement", response_model=schemas.ListingResponse, status_code=201)
async def create_advertisement(
    ad_data: schemas.ListingCreate,
    session: SessionDep,
    current_user: CurrentUserRequired
):
    """Создать новое объявление (только авторизованный пользователь)."""
    new_ad = await create_listing(session, ad_data, current_user.id)
    return new_ad

@app.get("/advertisement/{advertisement_id}", response_model=schemas.ListingResponse)
async def get_advertisement(
    advertisement_id: int,
    session: SessionDep,
    current_user: CurrentUserOptional = None  # не используется, но оставим для единообразия
):
    """Получить объявление по ID (доступно всем)."""
    ad = await get_listing_by_id(session, advertisement_id)
    return ad

@app.patch("/advertisement/{advertisement_id}", response_model=schemas.ListingResponse)
async def update_advertisement(
    advertisement_id: int,
    ad_update: schemas.ListingUpdate,
    session: SessionDep,
    current_user: CurrentUserRequired
):
    """Обновить объявление (только владелец или админ)."""
    updated_ad = await update_listing(session, advertisement_id, ad_update, current_user)
    return updated_ad

@app.delete("/advertisement/{advertisement_id}", response_model=schemas.OKResponse)
async def delete_advertisement(
    advertisement_id: int,
    session: SessionDep,
    current_user: CurrentUserRequired
):
    """Удалить объявление (только владелец или админ)."""
    await delete_listing(session, advertisement_id, current_user)
    return schemas.OKResponse()

@app.get("/advertisement", response_model=list[schemas.ListingResponse])
async def search_advertisements(
    session: SessionDep,
    title: Optional[str] = Query(None, description="Фильтр по заголовку (содержит)"),
    description: Optional[str] = Query(None, description="Фильтр по описанию (содержит)"),
    author: Optional[str] = Query(None, description="Фильтр по имени автора (содержит)"),
    price_min: Optional[float] = Query(None, ge=0, description="Минимальная цена"),
    price_max: Optional[float] = Query(None, ge=0, description="Максимальная цена"),
    skip: int = Query(0, ge=0, description="Сколько пропустить"),
    limit: int = Query(100, ge=1, le=1000, description="Размер страницы")
):
    """Поиск объявлений по критериям (доступно всем)."""
    ads = await search_listings(
        session,
        title=title,
        description=description,
        author=author,
        price_min=price_min,
        price_max=price_max,
        skip=skip,
        limit=limit
    )
    return ads

