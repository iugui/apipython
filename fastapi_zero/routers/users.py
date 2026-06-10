from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from fastapi_zero.database import get_session
from fastapi_zero.models import User
from fastapi_zero.schemas import FilterPage, UserList, UserPublic, UserSchema
from fastapi_zero.security import get_current_user, get_password_hash

router = APIRouter(
    prefix='/users',
    tags=['users'],
)

AnnotatedSession = Annotated[Session, Depends(get_session)]
AnnotatedCurrentUser = Annotated[User, Depends(get_current_user)]
AnnotatedFilterPage = Annotated[FilterPage, Query()]


@router.post('/', status_code=HTTPStatus.CREATED, response_model=UserPublic)
def create_user(user: UserSchema, session: AnnotatedSession):

    db_user = session.scalar(
        select(User).where((User.username == user.username) | (User.email == user.email))
    )

    if db_user:
        raise HTTPException(status_code=HTTPStatus.BAD_REQUEST, detail='Usuário já cadastrado')

    # Criar um novo usuário
    new_user = User(
        username=user.username, email=user.email, password=get_password_hash(user.password)
    )

    # Adicionar o novo usuário ao banco de dados
    session.add(new_user)
    session.commit()
    session.refresh(new_user)

    return new_user


@router.get('/', status_code=HTTPStatus.OK, response_model=UserList)
def read_users(
    session: AnnotatedSession,
    current_user: AnnotatedCurrentUser,  # É aqui que cobramos autenticação
    filters: AnnotatedFilterPage,
):
    users = session.scalars(select(User).offset(filters.skip).limit(filters.limit))
    return {'users': list(users)}


@router.get('/{user_id}', status_code=HTTPStatus.OK, response_model=UserPublic)
def read_user(user_id: int, session: AnnotatedSession):
    user = session.scalar(select(User).where(User.id == user_id))
    if not user:
        raise HTTPException(status_code=HTTPStatus.NOT_FOUND, detail='Usuário não encontrado')
    return user


@router.put('/{user_id}', response_model=UserPublic)
def update_user(
    user_id: int,
    user: UserSchema,
    session: AnnotatedSession,
    current_user: AnnotatedCurrentUser,
):
    if current_user.id != user_id:
        raise HTTPException(status_code=HTTPStatus.FORBIDDEN, detail='Not enough permissions')
    try:
        current_user.username = user.username
        current_user.password = get_password_hash(user.password)
        current_user.email = user.email
        session.commit()
        session.refresh(current_user)

        return current_user

    except IntegrityError:
        raise HTTPException(
            status_code=HTTPStatus.CONFLICT,
            detail='Username or Email already exists',
        )


@router.delete('/{user_id}', status_code=HTTPStatus.OK, response_model=UserPublic)
def delete_user(
    user_id: int,
    session: AnnotatedSession,
    current_user: AnnotatedCurrentUser,
):
    if current_user.id != user_id:
        raise HTTPException(status_code=HTTPStatus.FORBIDDEN, detail='Not enough permissions')

    session.delete(current_user)
    session.commit()
    return current_user
