# Product permissions

Anyone can browse the furniture. A user has to log in to add, edit or delete a product.

I used Django sessions for login and `IsAuthenticatedOrReadOnly` for the API. I also added `@login_required` to the form and delete views. Hiding the edit button alone would still let a guest submit a request directly.

## Run locally

Start PostgreSQL and create an empty database owned by your local user. From this folder, run the following commands.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp -n .env.example .env
python -c 'import secrets; print(secrets.token_urlsafe(50))'
```

Put the generated value in `SECRET_KEY` in your local `.env`. Fill in `DB_NAME`, `DB_USER` and `DB_PASSWORD`. Keep this file private. Use `DEBUG=True` only for local development.

```bash
python manage.py migrate
python manage.py seed_products
python manage.py createsuperuser
python manage.py runserver
```

## Try it

Open [the product list](http://127.0.0.1:8000/api/products/) before logging in. You can read the products. Use the login link, then try changing the stock of an existing product. Any signed-in user can do this.

| Request | Guest | Signed in |
| --- | --- | --- |
| `GET /api/products/` | 200 | 200 |
| `GET /api/products/{id}/` | 200 | 200 |
| `POST /api/products/` | 403 | 201 |
| `PATCH /api/products/{id}/` | 403 | 200 |
| `DELETE /api/products/{id}/` | 403 | 204 |

These codes assume valid data and an existing product for detail requests. A signed-in user who submits a price of zero gets a validation error with status 400.

## Tests

Run `python manage.py test catalog -v 2`. Django creates a temporary test database, so the local PostgreSQL role needs permission to create databases.

## What I learned

Logging in tells Django who is making the request. The permission rule decides what that person can do. For example, a guest can see the stock of a chair, but changing it requires login.
