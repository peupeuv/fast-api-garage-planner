from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class GarageBase(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    city: str = Field(min_length=1, max_length=80)
    address: str | None = Field(default=None, max_length=255)


class GarageCreate(GarageBase):
    pass


class GarageUpdate(GarageBase):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    city: str | None = Field(default=None, min_length=1, max_length=80)
    address: str | None = Field(default=None, max_length=255)


class GarageRead(GarageBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime