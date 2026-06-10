from http import HTTPStatus

from jwt import decode

from fastapi_zero.security import create_access_token
from fastapi_zero.settings import Settings

settings = Settings()


def test_create_access_token():
    # Arranjo
    data = {'sub': 'testuser'}
    token = create_access_token(data)

    # Ação
    # Decodificando o token para verificar seu conteúdo
    decoded_data = decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])

    # Asserção
    assert decoded_data['sub'] == 'testuser'
    assert 'exp' in decoded_data  # Verifica se a chave de expiração está presente


def test_jwt_invalid_token(client):
    response = client.delete('/users/1', headers={'Authorization': 'Bearer token-invalido'})

    assert response.status_code == HTTPStatus.UNAUTHORIZED
    assert response.json() == {'detail': 'Não foi possível validar as credenciais'}


def test_get_current_user_not_found__exercicio(client):
    data = {'no-email': 'test'}
    token = create_access_token(data)

    response = client.delete(
        '/users/1',
        headers={'Authorization': f'Bearer {token}'},
    )

    assert response.status_code == HTTPStatus.UNAUTHORIZED
    assert response.json() == {'detail': 'Não foi possível validar as credenciais'}


def test_get_current_user_does_not_exists__exercicio(client):
    data = {'sub': 'test@test'}
    token = create_access_token(data)

    response = client.delete(
        '/users/1',
        headers={'Authorization': f'Bearer {token}'},
    )

    assert response.status_code == HTTPStatus.UNAUTHORIZED
    assert response.json() == {'detail': 'Não foi possível validar as credenciais'}
