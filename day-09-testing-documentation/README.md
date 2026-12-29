# Testing the furniture API

I tested the product API from Day 8. I wanted to check what happened to the data after a failed request. For example, when I send negative stock, the API should return `400` and keep the old stock in the database.

## Run the tests

Start PostgreSQL and create a local database named `furniture_testing`. The database user needs permission to create a separate test database. Run these commands from this folder.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp -n .env.example .env
python -c 'import secrets; print(secrets.token_urlsafe(50))'
```

Put the generated key in `SECRET_KEY` in the local `.env` file. Fill in `DB_USER` and `DB_PASSWORD`. Keep the file private.

```bash
python manage.py test catalog -v 2
```

Django creates a temporary PostgreSQL database for the tests. I used `unittest.mock.patch` for the supplier calls, so the tests can run with the supplier offline.

| File | What it checks |
| --- | --- |
| [test_api.py](catalog/test_api.py) | Product creation, reading, editing, deletion, login and invalid fields |
| [test_filters.py](catalog/test_filters.py) | Price limits, categories, stock, empty results and page links |
| [test_supplier.py](catalog/test_supplier.py) | Supplier stock, missing products, bad replies, connection errors and timeouts |
| [tests.py](catalog/tests.py) | Form validation and login checks on the website |

## Try the API

```bash
python manage.py migrate
python manage.py seed_products
python manage.py createsuperuser
python manage.py runserver
```

Open [the product list](http://127.0.0.1:8000/api/products/). Anyone can browse the catalog. For writes, log in at `/api-auth/login/` and use the browsable API. Django checks the session and CSRF token.

| Method | Route | Access | Success |
| --- | --- | --- | --- |
| GET | `/api/products/` | Public | 200 |
| GET | `/api/products/{id}/` | Public | 200 |
| POST | `/api/products/` | Signed in | 201 |
| PATCH | `/api/products/{id}/` | Signed in | 200 |
| DELETE | `/api/products/{id}/` | Signed in | 204, empty body |
| GET | `/api/products/{id}/supplier/` | Public | 200 |

### Find a chair

The list shows two items per page. Filters use category names and include both price limits. Try `page=2` when the response has a next page.

```bash
curl -H 'Accept: application/json' 'http://127.0.0.1:8000/api/products/?category=Office&min_price=400&max_price=900&available=true'
```

With fresh sample data, the chair is the only match. IDs can differ in an existing database.

```json
{
  "count": 1,
  "next": null,
  "previous": null,
  "results": [
    {"id": 1, "name": "Chair", "price": "450.00", "stock": 10, "category": 1}
  ]
}
```

### Add and update a product

Send this JSON to `POST /api/products/` after login. Use an existing category ID.

```json
{"name": "Lamp", "price": "120.00", "stock": 4, "category": 1}
```

The response includes the new ID. For example, with ID 6 the response is `201`.

```json
{"id": 6, "name": "Lamp", "price": "120.00", "stock": 4, "category": 1}
```

Send `{"stock": 2}` to `PATCH /api/products/6/` to change the stock. Use `GET /api/products/6/` to check it. After `DELETE /api/products/6/`, the same GET returns `404`.

### Reproduce an error

Request `GET /api/products/?min_price=900&max_price=400`. The minimum is higher than the maximum, so the serializer returns `400`.

```json
{"non_field_errors": ["Minimum price cannot exceed maximum price."]}
```

A guest who tries to edit a product gets `403`. An unknown product or page returns `404`.

### Check a supplier timeout

In another terminal, run `python3 mock_supplier.py`. For the sample chair, `GET /api/products/1/supplier/` returns `{"name": "Chair", "supplier_stock": 15}`.

Stop the supplier and restart it with `python3 mock_supplier.py --delay 3`. Repeat the request. The API waits two seconds, logs the product ID and returns `504`.

```json
{"detail": "The supplier took too long to respond."}
```

An offline supplier or an invalid reply returns `502`. The product list still works because it reads from PostgreSQL.
