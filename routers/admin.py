from fastapi import APIRouter, Depends
from security.dependencies import require_admin

router = APIRouter(prefix="/admin", tags=["Administration"])

@router.get("/welcome")
def bienvenue_admin(
    admin: dict = Depends(require_admin)
):
    return {"message": "Bienvenue dans l'administration Kwaze"}