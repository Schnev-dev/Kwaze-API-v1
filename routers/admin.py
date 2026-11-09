from fastapi import APIRouter, Depends
from security.dependencies import require_admin

router = APIRouter(prefix="/admin", tags=["Administration"])

@router.get("/users")
def lister_utilisateurs(
    admin: dict = Depends(require_admin)
):
    return {"message": "Bienvenue dans l'administration Kwaze"}