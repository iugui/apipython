from http import HTTPStatus

from fastapi.testclient import TestClient


def test_get_token_should_return_ok_and_access_token(
    client: TestClient, user_with_encrypted_password
):
    response = client.post(
        '/auth/token',
        data={
            'username': user_with_encrypted_password.username,
            'password': 'secret',
        },
    )

    assert response.status_code == HTTPStatus.OK
    assert 'access_token' in response.json()
    assert response.json()['token_type'] == 'bearer'
