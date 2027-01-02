import os
import pytest

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

load_dotenv()

@pytest.fixture(scope="session")
def test_engine():
    """
    Create a test database engine.
    """
    database_url = os.environ["TEST_DATABASE_URL"]
    url = make_url(database_url)

    if url.database != "kwazeapi_test_db":
        raise RuntimeError(
            "Tests must use kwazeapi_test_db"
        )

    engine = create_engine(database_url)

    try:
        with engine.connect() as connection:
            database_name = connection.scalar(
                text("SELECT current_database()")
            )

            if database_name != "kwazeapi_test_db":
                raise RuntimeError("Unsafe test database")

        yield engine

    finally:
        engine.dispose()


@pytest.fixture(scope="function")
def db_session(test_engine):
    """
    Create a database session for each test.
    """
    with test_engine.connect() as connection:
        transaction = connection.begin()

        session = Session(
            bind=connection,
            join_transaction_mode="create_savepoint"
        )

        try:
            yield session

        finally:
            session.close()

            if transaction.is_active:
                transaction.rollback()
