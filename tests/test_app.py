from http import HTTPStatus


def test_root_deve_retornar_ok_e_ola_mundo(client):
    # Arrange
    # client = TestClient(app)

    # Act
    response = client.get('/')

    # Assert
    assert response.status_code == HTTPStatus.OK
    assert response.json() == {'message': 'Olá, mundo!'}


"""
def test_update_user_should_return_ok_and_updated_user(
    client: TestClient, token: str, user_with_encrypted_password
):
    response = client.put(
        '/users/1',
        headers={'Authorization': f'Bearer {token}'},
        json={
            'username': 'alice_updated',
            'email': 'alice_updated@email.com',
            'password': 'secret_updated',
        },
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json() == {
        'username': 'alice_updated',
        'email': 'alice_updated@email.com',
    }
"""


"""
def test_update_user_should_return_forbidden_if_user_id_does_not_match_current_user(
    client: TestClient, token: str, user_with_encrypted_password, users
):
    response = client.put(
        '/users/2',  # Tentando atualizar o usuário com ID 2, mas o token é do usuário com ID 1
        headers={'Authorization': f'Bearer {token}'},
        json={
            'username': 'alice_updated',
            'email': 'alice_updated@email.com',
            'password': 'secret_updated',
        },
    )

    assert response.status_code == HTTPStatus.FORBIDDEN
    assert response.json() == {'detail': 'Você não tem permissão para atualizar este usuário'}
"""


"""
def test_update_user_should_return_not_found_if_user_not_exists(
    client: TestClient, user_with_encrypted_password, token: str
):
    response = client.put(
        '/users/999',
        headers={'Authorization': f'Bearer {token}'},
        json={
            'username': 'non_existent',
            'email': 'non_existent@email.com',
            'password': 'secret',
        },
    )

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json() == {'detail': 'Usuário não encontrado'}
"""

"""
def test_update_user_should_return_bad_request_if_username_or_email_already_exists(
    client: TestClient, token: str, users
):

    # Act
    response = client.put(
        '/users/3',
        headers={'Authorization': f'Bearer {token}'},
        json={
            'username': 'carlos',  # Username já existe (teste das duas formas)
            'email': 'carlos@email.com',  # Email já existe
            'password': 'secret_updated',
        },
    )

    # Assert
    assert response.status_code == HTTPStatus.BAD_REQUEST
    assert response.json() == {'detail': 'Username ou Email já existem'}
"""


"""
def test_delete_user_should_return_not_found_if_user_not_exists(client: TestClient, token: str):
    response = client.delete('/users/999', headers={'Authorization': f'Bearer {token}'})

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json() == {'detail': 'Usuário não encontrado'}
"""
