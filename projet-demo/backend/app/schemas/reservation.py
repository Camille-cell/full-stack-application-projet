
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator
from typing import Literal

class ReservationCreate(BaseModel):
    item_id: int = Field(gt=0)
    date_debut: date
    date_fin: date

    @model_validator(mode="after")
    def verifier_dates(self):
        if self.date_fin <= self.date_debut:
            raise ValueError(
                "date_fin doit être strictement postérieure à date_debut"
            )
        return self

class ReservationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    item_id: int
    borrower_id: int
    date_debut: date
    date_fin: date
    statut: str
    terminee_at: datetime | None


class ReservationBorrowerRead(ReservationRead):
    avis_depose: bool


class ReservationReminderRead(BaseModel):
    id: int
    item_id: int
    item_titre: str
    date_debut: date
    date_fin: date
    jours_avant_debut: int | None
    jours_avant_fin: int | None
    a_cloturer: bool
    peut_cloturer: bool
    emprunteur_nom_affiche: str | None


class ReservationUpdate(BaseModel):
    statut: Literal["annulee"]
