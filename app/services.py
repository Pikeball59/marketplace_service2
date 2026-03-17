from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_
from typing import Optional, List

from app import models
from app.auth import get_password_hash

async def create_user(session: AsyncSession, user_data) -> models.User:
    """Создание нового пользователя (хэширует пароль)."""
    stmt = select(models.User).where(models.User.username == user_data.username)
    result = await session.execute(stmt)
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Username already taken")

    new_user = models.User(
        username=user_data.username,
        hashed_password=get_password_hash(user_data.password),
        group=user_data.group if hasattr(user_data, "group") and user_data.group else "user"
    )
    session.add(new_user)
    await session.commit()
    await session.refresh(new_user)
    return new_user

async def get_user_by_id(session: AsyncSession, user_id: int) -> models.User:
    """Получение пользователя по ID или 404."""
    stmt = select(models.User).where(models.User.id == user_id)
    result = await session.execute(stmt)
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user

async def update_user(session: AsyncSession, user_id: int, update_data, current_user: models.User) -> models.User:
    """Обновление пользователя (только разрешённые поля, с проверкой прав)."""
    user = await get_user_by_id(session, user_id)

    if current_user.id != user_id and current_user.group != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not enough permissions")

    update_dict = update_data.model_dump(exclude_unset=True)

    if "group" in update_dict and current_user.group != "admin":
        raise HTTPException(status_code=403, detail="Cannot change group")

    if "username" in update_dict:
        existing = await session.execute(select(models.User).where(models.User.username == update_dict["username"]))
        if existing.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="Username already taken")

    if "password" in update_dict:
        update_dict["hashed_password"] = get_password_hash(update_dict.pop("password"))

    for key, value in update_dict.items():
        setattr(user, key, value)

    await session.commit()
    await session.refresh(user)
    return user

async def delete_user(session: AsyncSession, user_id: int, current_user: models.User) -> None:
    """Удаление пользователя с проверкой прав."""
    user = await get_user_by_id(session, user_id)

    if current_user.id != user_id and current_user.group != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not enough permissions")

    await session.delete(user)
    await session.commit()

async def create_listing(session: AsyncSession, listing_data, user_id: int) -> models.Listing:
    """Создание объявления для указанного пользователя."""
    new_listing = models.Listing(
        **listing_data.model_dump(),
        user_id=user_id
    )
    session.add(new_listing)
    await session.commit()
    await session.refresh(new_listing)
    await session.refresh(new_listing, ["user"])
    return new_listing


async def get_listing_by_id(session: AsyncSession, listing_id: int) -> models.Listing:
    """Получить объявление по ID или 404 (подгружая пользователя)."""
    stmt = select(models.Listing).where(models.Listing.id == listing_id)
    result = await session.execute(stmt)
    listing = result.scalar_one_or_none()
    if not listing:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Listing not found")
    # Для поля author подгружаем пользователя
    await session.refresh(listing, ["user"])
    return listing

async def update_listing(session: AsyncSession, listing_id: int, update_data, current_user: models.User) -> models.Listing:
    """Обновление объявления с проверкой прав."""
    listing = await get_listing_by_id(session, listing_id)

    if listing.user_id != current_user.id and current_user.group != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not enough permissions")

    update_dict = update_data.model_dump(exclude_unset=True)
    for key, value in update_dict.items():
        setattr(listing, key, value)

    await session.commit()
    await session.refresh(listing)
    await session.refresh(listing, ["user"])
    return listing

async def delete_listing(session: AsyncSession, listing_id: int, current_user: models.User) -> None:
    """Удаление объявления с проверкой прав."""
    listing = await get_listing_by_id(session, listing_id)

    if listing.user_id != current_user.id and current_user.group != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not enough permissions")

    await session.delete(listing)
    await session.commit()

async def search_listings(
        session: AsyncSession,
        title: Optional[str] = None,
        description: Optional[str] = None,
        author: Optional[str] = None,  # поиск по имени автора
        price_min: Optional[float] = None,
        price_max: Optional[float] = None,
        skip: int = 0,
        limit: int = 100
) -> List[models.Listing]:
    """Поиск объявлений с фильтрацией (подгружая пользователя)."""
    query = select(models.Listing).join(models.User)

    if title:
        query = query.where(models.Listing.title.contains(title))
    if description:
        query = query.where(models.Listing.description.contains(description))
    if author:
        query = query.where(models.User.username.contains(author))
    if price_min is not None:
        query = query.where(models.Listing.price >= price_min)
    if price_max is not None:
        query = query.where(models.Listing.price <= price_max)

    query = query.offset(skip).limit(limit)
    result = await session.execute(query)
    listings = result.scalars().all()
    # Подгружаем пользователей для каждого объявления
    for listing in listings:
        await session.refresh(listing, ["user"])
    return listings

