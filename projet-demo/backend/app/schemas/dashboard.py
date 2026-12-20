from pydantic import BaseModel, ConfigDict


class DashboardItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    titre: str
    disponible: bool


class DashboardRead(BaseModel):
    emprunts_actifs: int
    emprunts_termines: int
    prets_actifs: int
    prets_termines: int
    objets_possedes: int
    objets: list[DashboardItemRead]
