from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db.orm import get_db_session

router = APIRouter()


@router.get("/database-check")
def database_check(
    db: Session = Depends(get_db_session)
):
    database_name = db.execute(
        text("SELECT current_database()")
    ).scalar()


    return {
        "status": "connected",
        "database": database_name
    }
