# MiniTwitter - Clone Funcional (Projeto Final EBAC)

Aplicação web monolítica desenvolvida com **Django**, **Django REST Framework** e **HTML/CSS/JavaScript**, permitindo cadastro de usuários, edição de perfil, sistema de seguir/seguidores, feed personalizado, curtidas e comentários.

## Funcionalidades
- Cadastro e autenticação de usuários
- Edição opcional de nome, senha e foto de perfil
- Seguir e deixar de seguir usuários, com lista de seguidores e seguindo
- Feed exibindo postagens apenas dos usuários seguidos
- Curtidas e comentários em tempo real via API REST

## Como rodar localmente
1. Clone o repositório:
   `git clone https://github.com`
2. Instale as dependências com Poetry:
   `poetry install`
3. Aplique as migrações do banco de dados:
   `poetry run python manage.py migrate`
4. Inicie o servidor:
   `poetry run python manage.py runserver`
5. Acesse `http://127.0.0` no navegador.
