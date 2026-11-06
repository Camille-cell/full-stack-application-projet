
from datetime import date

from pydantic import BaseModel, ConfigDict, Field
from typing import Literal

class ReservationCreate(BaseModel):
    item_id: int = Field(gt=0)
    borrower_id: int = Field(gt=0)
    date_debut: date
    date_fin: date


class ReservationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    item_id: int
    borrower_id: int
    date_debut: date
    date_fin: date
    statut: str


class ReservationUpdate(BaseModel):
    statut: Literal["annulee"]
