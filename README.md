# Projeto Fast API (Dunossauro)

## 1 - Configurando o ambiente

Necessário instalar pipx e poetry.

**Criando um projeto com poetry**

```sh
poetry new --flat nome_do_projeto
```

A flag --flat cria um projeto sem a pasta src.

**Instalando a versão do python no nosso projeto**

```sh
poetry python install 3.13
```

Para ver todas as versões do python instalados podemos usar o 

```sh
poetry python list
```

**Indicando ao poetry qual versão do python usar (criando o ambiente virtual)**

```sh
poetry env use 3.13
```

Se quiser instalar a partir do arquivo toml basta usar o poetry install

```sh
poetry install
```

### 1.1 - Instalando o fastapi

Primeiramente entre no ambiente virtual usando o comando

```sh
poetry shell
```

Agora instale a biblioteca

```sh
poetry add fastapi[standard]
```

Será necessário ajustar o interpretador do VSCode para que o código funcione corretamente.

Use o comando 

```sh
poetry env info
```

Para pegar as informações do ambiente. Vá até o Virtualenv Executable, copie e cole o caminho.

### 1.2 - Iniciando o servidor

```sh
fastapi dev fastapi_zero/app.py
```

### 1.3 - Ferramentas utilizadas

- Ruff: Linter e formatador
- Pytest: Para escrever os testes
- Taskipy: Para não termos que lembrar todos os comandos da aplicação

```sh
poetry add --group dev ruff
```

Configurando o Ruff no arquivo .toml:

[tool.ruff]
line-length = 79
extend-exclude = ['migrations']

[tool.ruff.lint]
preview = true
select = ['I', 'F', 'E', 'W', 'PL', 'PT']

[tool.ruff.format]
preview = true
quote-style = 'single'

Para checar nós usamos o comando 

```sh
ruff check
```

Para consertar os erros:

```sh
ruff format
```

```sh
ruff check
```

**Pytest**

```sh
poetry add --group dev pytest pytest-cov
```

Configurando o pytest

[tool.pytest.ini_options]
pythonpath = "."
addopts = '-p no:warnings'

Para rodar o pytest

```sh
pytest --cov=fastapi_zero -vv
coverage html
```

**Taskipy**

Instalando:

```sh
poetry add --group dev taskipy
```

Configuração:

[tool.taskipy.tasks]
lint = 'ruff check'
pre_format = 'ruff check --fix'
format = 'ruff format'
run = 'fastapi dev fastapi_zero/app.py'
pre_test = 'task lint'
test = 'pytest -s -x --cov=fastapi_zero -vv'
post_test = 'coverage html'

Comandos:

```sh
task run
task format
task test
```

### 1.4 - Criando o .gitignore

```sh
pipx run ignr -p python > .gitignore
```

## 2 - Criando rotas

```python
from fastapi import FastAPI

app = FastAPI()

@app.get('/')
def read_root():
    return {'message':'Olá, mundo!'}

```

## 3 - Testando as rotas

Dentro da pasta test vamos criar um arquivo chamado test_app.py

```python
from http import HTTPStatus

from fastapi.testclient import TestClient

from fastapi_zero.app import app


def test_root_deve_retornar_ok_e_ola_mundo():
    # Arrange
    client = TestClient(app)

    # Act
    response = client.get('/')

    # Assert
    assert response.status_code == HTTPStatus.OK
    assert response.json() == {'message': 'Olá, mundo!'}
```

Para melhorar o aviso de errros

```sh
pytest -W error
```

```sh
pytest -W error::ResourceWarning
```

## 4 - Como retornar páginas HTML

```python
@app.get(
    '/pagina-html', status_code=HTTPStatus.OK, response_class=HTMLResponse
)
def read_page():
    return """
    <html>
        <head>
            <meta charset='utf-8'/>
            <title>Meu Site</title>
        </head>
        <body>
            <h1>Minha página com Python</h1>
        </body>
    </html>"""
```

## 5 - Banco de dados

Passo 1) Instale a biblioteca SQLAlchemy, é ela que fará a interação com o banco de dados.

```sh
poetry add sqlalchemy
```

Passo 2) Configure o banco de dados

Uma boa prática é fazer da seguinte forma:

```sh
poetry add pydantic-settings
```

Crie um arquivo chamado settings.py

```py
#fast_zero/settings.py
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file='.env', env_file_encoding='utf-8'
    )

    DATABASE_URL: str = Field(init=False)
```

Agora crie um arquivo .env

DATABASE_URL="sqlite:///database.db"

Pronto. Agora o banco de dados já está configurado.

Para criar um modelo:

```py
# models.py
from datetime import datetime

from sqlalchemy import func
from sqlalchemy.orm import Mapped, mapped_column, registry

table_registry = registry()


@table_registry.mapped_as_dataclass
class User:
    __tablename__ = 'users'
    id: Mapped[int] = mapped_column(
        init=False, primary_key=True, autoincrement=True
    )
    username: Mapped[str] = mapped_column(unique=True)
    email: Mapped[str] = mapped_column(unique=True)
    password: Mapped[str] = mapped_column()
    created_at: Mapped[datetime] = mapped_column(
        init=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        init=False, server_default=func.now(), onupdate=func.now()
    )
```

Para conectar de fato com o banco precisamos importar as configurações 

```py
from fastapi_zero.settings import Settings
from sqlalchemy.orm import Session

engine = create_engine(Settings().DATABASE_URL)
    session = Session(engine)
```

O banco de dados é uma dependência do nosso projeto, então a boa prática é criar um arquivo database.py

```py
from sqlalchemy import create_engine
from sqlalchemy.orm import Session


from fastapi_zero.settings import Settings

engine = create_engine(Settings().DATABASE_URL)
session = Session(engine)

def get_session():
    with Session(engine) as session:
        yield session
```

Então para usarmos nas nossas rotas vamos usar a injeção de dependencia

```py
from fastapi import FastAPI, HTTPException, Depends
from fastapi_zero.database import get_session

@app.post('/users/', status_code=HTTPStatus.CREATED, response_model=UserPublic)
def create_user(user: UserSchema, session=Depends(get_session)):

    db_user = session.scalar(
        select(User).where(
            (User.username == user.username) | (User.email == user.email)
        )
    )

    if db_user:
        raise HTTPException(
            status_code=HTTPStatus.BAD_REQUEST, detail='Usuário já cadastrado'
        )

    # Criar um novo usuário
    new_user = User(
        username=user.username, email=user.email, password=user.password
    )

    # Adicionar o novo usuário ao banco de dados
    session.add(new_user)
    session.commit()
    session.refresh(new_user)

    return new_user
```

Para testar primeiro vamos precisar configurar o arquivo conftest.py

```py
@pytest.fixture
def client():
    def get_session_override():
        return session
    with TestClient(app) as client:
        app.dependency_overrides[get_session] = get_session_override
        yield client
    app.dependency_overrides.clear()
```

## 6 - Alembic (migrations para o banco de dados)

Criando a pasta de migrações

```sh
alembic init migrations
```

A configuração do banco de dados é feita no arquivo env.py dentro da pasta migration

```py
from fastapi_zero.settings import Settings
from fastapi_zero.models import table_registry

config.set_main_option('sqlalchemy.url', Settings().DATABASE_URL)

target_metadata = table_registry.metadata
```

**Gerando a migração:**

```sh
alembic revision --autogenerate -m "Criando a tabela de usuários"
```

**Aplicando a migração:**

```sh
alembic upgrade head
```

Para reverter

```sh
alembic downgrade -1
```

## 7 - Armazenar senhas de forma segura

```sh
poetry add "pwdlib[argon2]"
```

```py
# security.py

from pwdlib import PasswordHash

# Criando um contexto de hash de senha usando o algoritmo recomendado
pwd_context = PasswordHash.recommended()


# Função para gerar o hash de uma senha
def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


# Função para verificar uma senha fornecida contra um hash armazenado
def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)
```

```py
# app.py

from fastapi_zero.security import get_password_hash, verify_password

# Na rota post
password=get_password_hash(user.password)

# Na rota put
user_db.password = get_password_hash(user.password)
```

## 8 - Autenticação e autorização

```py
# app.py

from fastapi.security import OAuth2PassordRequestForm

@app.post('/token')
def login_for_access_token(
    form_data: OAuth2PassordRequestForm = Depends(),
    session: Session = Depends(get_session)
)
```

## 9 - Geração de Tokens

```sh
poetry add pyjwt
```

```sh
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from jwt import encode

# Constantes provisórias, vamos ajustar na aula 07
SECRET_KEY = 'your-very-secret-and-exclusive-key'
ALGORITHM = 'HS256'
ACCESS_TOKEN_EXPIRE_MINUTES = 30


def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.now(tz=ZoneInfo('UTC')) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )
    to_encode.update({'exp': expire})
    encoded_jwt = encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt
```