from sqlalchemy import text
from app.db.orm import SessionLocal
from app.db.session import get_db_connection


def test_database_connection():
    connection  = get_db_connection()

    assert connection is not None
    assert connection.closed == False

    connection.close()


    assert connection.closed == True


def test_database_query():
    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT current_user, current_database();"

            )

            result =cursor.fetchone()

        assert result[0] == "cbms_app"
        assert result[1] == "cbms_db"

    finally:
        connection.close()

def test_sqlalchemy_database_session():
    db = SessionLocal()

    try:
        result = db.execute(
            text("SELECT current_database()")
        ).scalar()

        assert result == "cbms_db"

    finally:
        db.close()
