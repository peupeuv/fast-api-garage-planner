from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, update, delete
from sqlalchemy.ext.asyncio import AsyncSession

from garage_planner.db.session import get_session
from garage_planner.models import Garage
from garage_planner.schemas.garage import GarageCreate, GarageRead, GarageUpdate    

router = APIRouter(prefix="/garages", tags=["garages"])
SessionDep = Annotated[AsyncSession, Depends(get_session)]

async def get_garage_or_404(
    garage_id: int,
    session: SessionDep,
) -> Garage:
    garage = await session.get(Garage, garage_id)
    if garage is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Garage not found")
    return garage

@router.post("", response_model=GarageRead, status_code=status.HTTP_201_CREATED)
async def create_garage(payload: GarageCreate, session: SessionDep) -> Garage:
    garage = Garage(**payload.model_dump())
    session.add(garage)
    await session.commit()
    await session.refresh(garage)  # récupère id et created_at générés par PostgreSQL
    return garage


@router.get("", response_model=list[GarageRead])
async def list_garages(
    session: SessionDep,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
    city: str | None = None,
) -> list[Garage]:
    stmt = select(Garage).order_by(Garage.id)
    if city is not None:
        stmt = stmt.where(Garage.city == city)
    stmt = stmt.limit(limit).offset(offset)
    return (await session.scalars(stmt)).all()


@router.get("/{garage_id}", response_model=GarageRead)
async def get_garage(
    garage: Annotated[Garage, Depends(get_garage_or_404)],
) -> Garage:
    return garage
    

@router.patch("/{garage_id}", response_model=GarageRead, status_code=status.HTTP_200_OK)
async def update_garage(
    garage: Annotated[Garage, Depends(get_garage_or_404)],
    payload: GarageUpdate,
    session: SessionDep,
) -> Garage:
    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(garage, field, value)
    session.add(garage)
    await session.commit()
    return garage

@router.delete("/{garage_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_garage(
    garage: Annotated[Garage, Depends(get_garage_or_404)],
    session: SessionDep,
) -> None:
    await session.delete(garage)
    await session.commit()