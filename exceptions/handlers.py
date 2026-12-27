from fastapi import Request, FastAPI, status
from fastapi.responses import JSONResponse
from sqlalchemy.exc import OperationalError

from exceptions.user_exceptions import KwazeException

import logging

logger = logging.getLogger(__name__)


async def domain_error_handler(
    request: Request,
    exc: KwazeException
) -> JSONResponse:
    """
    Gestionnaire générique pour les exceptions métier.
    Utilise le code et le status_code définis sur l'exception.
    """
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.code,
            "message": str(exc)
        }
    )


async def operational_error_handler(
    request: Request,
    exc: OperationalError
) -> JSONResponse:
    """
    Gestionnaire pour les erreurs SQLAlchemy OperationalError.
    Renvoie 503 si la base est indisponible, 500 sinon.
    """
    driver_error = exc.orig

    sqlstate = (
        getattr(driver_error, "sqlstate", None)
        or getattr(driver_error, "pgcode", None)
        or ""
    )

    unavailable = (
        exc.connection_invalidated
        or (sqlstate is not None and sqlstate.startswith("08"))
        or sqlstate in {"57P01", "57P02", "57P03"}
    )

    logger.error(
        "Database operational error on %s %s: sqlstate=%s",
        request.method,
        request.url.path,
        sqlstate,
    )

    if unavailable:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "error": "SERVICE_UNAVAILABLE",
                "message": "Le service est temporairement indisponible"
            }
        )

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "INTERNAL_ERROR",
            "message": "Une erreur est survenue lors de l'accès à la base de données"
        }
    )


def register_exception_handlers(app: FastAPI) -> None:
    """
    Enregistre les gestionnaires d'exceptions pour l'application.
    """
    app.add_exception_handler(KwazeException, domain_error_handler)
    app.add_exception_handler(OperationalError, operational_error_handler)
