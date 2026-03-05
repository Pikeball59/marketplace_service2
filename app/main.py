from fastapi import FastAPI, Depends, Query
from typing import Annotated, Optional
from sqlalchemy.ext.asyncio import AsyncSession

from app.lifespan import lifespan
from app import models, schemas
from app.dependencies import get_db_session
from app.services import add_item, get_item, update_item, delete_item, get_listings

app = FastAPI(
    title="Marketplace Service",
    description="Service for buying/selling listings",
    version="0.1.0",
    lifespan=lifespan
)

SessionDep = Annotated[AsyncSession, Depends(get_db_session)]

@app.post("/listing", response_model=schemas.ListingResponse)
async def create_listing(
    listing_data: schemas.ListingCreate,
    session: SessionDep
):
    """Создать новое объявление"""
    new_listing = await add_item(session, models.Listing, listing_data)
    return new_listing

@app.get("/listing/{listing_id}", response_model=schemas.ListingResponse)
async def get_listing(
    listing_id: int,
    session: SessionDep
):
    """Получить объявление по ID"""
    listing = await get_item(session, models.Listing, listing_id)
    return listing

@app.patch("/listing/{listing_id}", response_model=schemas.ListingResponse)
async def update_listing(
    listing_id: int,
    listing_update: schemas.ListingUpdate,
    session: SessionDep
):
    """Обновить объявление"""
    updated_listing = await update_item(session, models.Listing, listing_id, listing_update)
    return updated_listing

@app.delete("/listing/{listing_id}", response_model=schemas.OKResponse)
async def delete_listing(
    listing_id: int,
    session: SessionDep
):
    """Удалить объявление"""
    await delete_item(session, models.Listing, listing_id)
    return schemas.OKResponse()

@app.get("/listing", response_model=list[schemas.ListingResponse])
async def search_listings(
    session: SessionDep,
    title: Optional[str] = Query(None, description="Фильтр по заголовку (содержит)"),
    description: Optional[str] = Query(None, description="Фильтр по описанию (содержит)"),
    author: Optional[str] = Query(None, description="Фильтр по автору (содержит)"),
    price_min: Optional[float] = Query(None, ge=0, description="Минимальная цена"),
    price_max: Optional[float] = Query(None, ge=0, description="Максимальная цена"),
    skip: int = Query(0, ge=0, description="Сколько пропустить"),
    limit: int = Query(100, ge=1, le=1000, description="Размер страницы")
):
    """Поиск объявлений по различным критериям"""
    listings = await get_listings(
        session,
        title=title,
        description=description,
        author=author,
        price_min=price_min,
        price_max=price_max,
        skip=skip,
        limit=limit
    )
    return listings