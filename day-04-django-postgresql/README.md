# Furniture Database

A Django project connected to PostgreSQL for managing furniture data.

## Features

- Category and Product models
- Foreign key relationships
- PostgreSQL database
- Django migrations
- Product filtering by category and price

## Setup

Install dependencies with pip install -r requirements.txt.

Create a PostgreSQL database and user.

Add DB_NAME, DB_USER, DB_PASSWORD and SECRET_KEY to a local .env file.

Run python manage.py migrate.

Run python manage.py runserver.

## Example Routes

- /products/
- /products/?category=Office
- /products/?max_price=1000
- /products/1/

## What I Learned

I learned how to connect Django to PostgreSQL.

I practiced creating models, applying migrations and querying data using Django ORM.
