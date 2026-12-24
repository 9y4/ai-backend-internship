# Furniture CRUD

A Django project for managing furniture products with PostgreSQL.

## Features

- Create, list, view, update and delete products
- Validate names, prices and stock
- Use Django forms and CSRF protection

## Setup

Install dependencies from requirements.txt.
Configure PostgreSQL and set DB_NAME, DB_USER, DB_PASSWORD and SECRET_KEY in a local .env file.

Run python manage.py migrate.
Run python manage.py seed_products.
Run python manage.py runserver.

## Tests

Run python manage.py test.

## What I Learned

I practiced Django forms, validation and CRUD operations.
I learned how CSRF protection works in forms.
