# Furniture API

I used Django REST Framework to return product data as JSON. The serializer checks the product fields before saving them.

## Setup

Install the packages with `python -m pip install -r requirements.txt`. Create a PostgreSQL database and add `DB_NAME`, `DB_USER`, `DB_PASSWORD` and `SECRET_KEY` to a local `.env` file.

```bash
python manage.py migrate
python manage.py seed_products
python manage.py test
python manage.py runserver
```

## Routes

- Use `GET` and `POST` on `/api/products/` to list and add products.
- Use `GET`, `PATCH` and `DELETE` on `/api/products/{id}/` to read, update or remove one product.

This version is for local practice. I added login and permissions in [Day 7](../day-07-authentication/).
