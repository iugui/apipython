from http import HTTPStatus

from fastapi import FastAPI

from fastapi_zero.routers import auth, users
from fastapi_zero.schemas import (
    Message,
)

app = FastAPI(
    title='Projeto FastAPI Dunossauro',
    description='Estudo de criação de uma API em fastapi',
)

app.include_router(auth.router)
app.include_router(users.router)


@app.get(
    '/',
    status_code=HTTPStatus.OK,
    response_model=Message,
    description='Rota inicial do projeto',
)
def read_root():
    return {'message': 'Olá, mundo!'}
