from contextlib import contextmanager
from datetime import datetime

import pytest
import pytest_asyncio
from fastapi.testclient import TestClient
from sqlalchemy import StaticPool, event
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine

from fastapi_zero.app import app
from fastapi_zero.database import get_session
from fastapi_zero.models import User, table_registry
from fastapi_zero.security import get_password_hash


@pytest.fixture
def client(session):
    def get_session_override():
        return session

    with TestClient(app) as client:
        app.dependency_overrides[get_session] = get_session_override
        yield client
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def session():
    engine = create_async_engine(
        'sqlite+aiosqlite:///:memory:',
        connect_args={'check_same_thread': False},
        poolclass=StaticPool,
    )

    async with engine.begin() as conn:
        await conn.run_sync(table_registry.metadata.create_all)

    # table_registry.metadata.create_all(engine)

    async with AsyncSession(engine, expire_on_commit=False) as session:
        yield session

    async with engine.begin() as conn:
        await conn.run_sync(table_registry.metadata.drop_all)

    # table_registry.metadata.drop_all(engine)
    # engine.dispose()


"""Fixture para mockar o tempo de criação dos usuários no banco de dados"""


@contextmanager
def _mock_db_time(*, model, time=datetime(2024, 1, 1)):
    def fake_time_handler(mapper, connection, target):
        if hasattr(target, 'created_at'):
            target.created_at = time
        if hasattr(target, 'updated_at'):
            target.updated_at = time

    event.listen(model, 'before_insert', fake_time_handler)

    yield time

    event.remove(model, 'before_insert', fake_time_handler)


@pytest.fixture
def mock_db_time():
    return _mock_db_time


@pytest_asyncio.fixture
async def user(session: AsyncSession):
    user = User(username='alice', email='alice@email.com', password='secret')
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user


@pytest.fixture
def user_with_encrypted_password(session):
    user = User(username='alice', email='alice@email.com', password=get_password_hash('secret'))
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@pytest.fixture
def users(session):
    user1 = User(username='carlos', email='carlos@email.com', password=get_password_hash('secret'))

    user2 = User(username='bob', email='bob@email.com', password=get_password_hash('secret'))

    session.add_all([user1, user2])
    session.commit()

    session.refresh(user1)
    session.refresh(user2)

    return user1, user2


@pytest.fixture
def token(client, user_with_encrypted_password):
    response = client.post(
        'auth/token',
        data={'username': user_with_encrypted_password.username, 'password': 'secret'},
    )
    return response.json()['access_token']
