from pydantic import (
    BaseModel,
    EmailStr,
    Field,
    StrictBool,
    field_validator,
)

GOOGLE_ISSUER = "https://accounts.google.com"


class GoogleClaims(BaseModel):
    iss: str
    sub: str = Field(min_length=1, max_length=255)
    email: EmailStr
    email_verified: StrictBool
    name: str | None = None
    picture: str | None = None

    @field_validator("sub")
    @classmethod
    def validate_sub(cls, v: str) -> str:
        """Le subject ne doit pas être vide ou ne contenir que des espaces."""
        v = v.strip()
        if not v:
            raise ValueError("Le subject ne peut pas être vide")
        return v

    @field_validator("iss")
    @classmethod
    def normalize_issuer(cls, v: str) -> str:
        """N'accepte que les émetteurs Google et normalise vers https://accounts.google.com."""
        issuer = v.strip().rstrip("/")
        if issuer == "accounts.google.com":
            return GOOGLE_ISSUER
        if issuer == GOOGLE_ISSUER:
            return GOOGLE_ISSUER
        raise ValueError(
            f"Émetteur non reconnu : {v!r}. "
            f"Attendu : {GOOGLE_ISSUER!r} ou 'accounts.google.com'"
        )

    @field_validator("email_verified")
    @classmethod
    def require_verified_email(cls, v: bool) -> bool:
        """Exige une adresse email vérifiée par Google."""
        if v is False:
            raise ValueError("L'adresse email doit être vérifiée")
        return v
