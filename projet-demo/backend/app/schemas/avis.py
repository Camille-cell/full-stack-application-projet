from pydantic import BaseModel, ConfigDict, Field, field_validator


class AvisCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    note: int = Field(strict=True, ge=1, le=5)
    commentaire: str | None = None

    @field_validator("commentaire")
    @classmethod
    def valider_commentaire(cls, value: str | None) -> str | None:
        if value is None:
            return None

        commentaire = value.strip()
        if not commentaire:
            return None
        if len(commentaire.split()) > 50:
            raise ValueError("Le commentaire ne peut pas dépasser 50 mots.")
        return commentaire


class AvisRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    note: int
    commentaire: str | None
    emprunteur_display_name_snapshot: str


class ReputationRead(BaseModel):
    preteur_id: int
    avis: list[AvisRead]
    nombre_avis: int
    moyenne: float | None
